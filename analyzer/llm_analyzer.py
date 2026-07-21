"""
The LLM layer: everything that actually talks to Claude lives here.

Two kinds of calls are made:

  1. "Map" calls  - one per batch of files: read this code, return a
                    structured analysis of every file in it.
  2. "Reduce" call - one final call: read all the per-file *summaries*
                    (not the raw code!) and produce the project overview.

Cost-control features built into this layer:

  - MODEL ROUTING: boilerplate layers (DTOs, entities, mappers...) are
    analyzed by a cheaper, faster model; layers with real business logic
    (controllers, services...) get the premium model. Same pipeline,
    roughly half the cost.
  - USAGE TRACKING: every response's real token counts are collected and
    turned into an estimated dollar cost, reported in the run summary and
    in the output JSON - so cost is measured, not guessed.
  - GRACEFUL FAILURES: if one batch fails permanently (network, rate
    limit, malformed response), we log it, record which files were
    affected, and carry on - one bad batch never kills a whole run.

Structured output is enforced by binding the Pydantic schemas from
schemas.py to the model - Claude must reply in that exact JSON shape,
and the reply is validated before we accept it.
"""

import os

from langchain_core.prompts import ChatPromptTemplate

from . import config
from .log import get_logger
from .schemas import BatchAnalysis, FileAnalysis, ProjectOverview, SourceFile

logger = get_logger(__name__)


def _require_api_key() -> None:
    """Fail early, with a clear message, if the API key isn't set."""
    if not os.getenv(config.API_KEY_ENV_VAR):
        raise EnvironmentError(
            f"{config.API_KEY_ENV_VAR} is not set (required for the "
            f"'{config.PROVIDER}' provider). Copy .env.example to .env and "
            "add your API key, or export it in your shell before running."
        )


def _build_llm(model_name: str):
    """Create the chat-model client for whichever provider is configured.

    All three providers speak the same LangChain interface, so the rest of
    the pipeline never needs to know which one is behind this function -
    that's what makes the program provider-agnostic.
    """
    common = dict(
        temperature=config.TEMPERATURE,        # 0 = repeatable answers
        max_tokens=config.MAX_OUTPUT_TOKENS,
        max_retries=config.MAX_RETRIES,        # automatic retry on API hiccups
        timeout=config.REQUEST_TIMEOUT_SECONDS,  # a hung request fails loudly
    )                                            # instead of waiting forever

    if config.PROVIDER == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=model_name, **common)

    if config.PROVIDER == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=model_name, **common)

    if config.PROVIDER == "openai":
        # "openai" here means any OpenAI-compatible endpoint - by default
        # NVIDIA NIM's free hosted models; also works for Groq and others
        # by changing OPENAI_COMPAT_BASE_URL in the .env file.
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=model_name,
            base_url=config.OPENAI_COMPAT_BASE_URL,
            api_key=os.getenv(config.API_KEY_ENV_VAR),
            **common,
        )

    raise ValueError(
        f"Unknown LLM_PROVIDER '{config.PROVIDER}'. "
        "Use 'anthropic', 'gemini', or 'openai'."
    )


# ---------------------------------------------------------------------------
# Usage accounting - turning response metadata into a cost report
# ---------------------------------------------------------------------------

class UsageTracker:
    """Adds up real token usage per model and estimates the dollar cost."""

    def __init__(self) -> None:
        self.by_model: dict[str, dict] = {}

    def record(self, model_name: str, raw_message) -> None:
        """Pull the token counts out of one LLM response and add them up."""
        usage = getattr(raw_message, "usage_metadata", None) or {}
        entry = self.by_model.setdefault(
            model_name, {"calls": 0, "input_tokens": 0, "output_tokens": 0}
        )
        entry["calls"] += 1
        entry["input_tokens"] += usage.get("input_tokens", 0)
        entry["output_tokens"] += usage.get("output_tokens", 0)

    def summary(self) -> dict:
        """Produce the cost report that goes into logs and the output JSON."""
        total_cost = 0.0
        for model, entry in self.by_model.items():
            # Look up the price sheet; unknown models simply get no estimate.
            prices = config.PRICING_PER_MTOK.get(model)
            if prices:
                cost = (
                    entry["input_tokens"] / 1_000_000 * prices["input"]
                    + entry["output_tokens"] / 1_000_000 * prices["output"]
                )
                entry["estimated_cost_usd"] = round(cost, 4)
                total_cost += cost
        return {
            "usage_by_model": self.by_model,
            "total_estimated_cost_usd": round(total_cost, 4),
        }


# ---------------------------------------------------------------------------
# Prompt for the per-batch ("map") analysis
# ---------------------------------------------------------------------------

BATCH_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        # The system message sets the LLM's role and the rules of the game.
        "You are a senior software engineer performing a code review of a "
        "Java Spring Boot application. You will receive several source files, "
        "plus a map of the project's folder structure so you can see how the "
        "files fit into the bigger picture. "
        "For EVERY file provided, produce an analysis entry. "
        "Be precise and factual - describe only what the code actually does. "
        "Copy each file_path exactly as given in the file headers. "
        "For key_methods, focus on business-relevant methods and skip "
        "boilerplate (plain getters/setters, generated code).",
    ),
    (
        "human",
        # The project map goes first (cheap context, big comprehension win),
        # then the actual code with clear separators.
        "PROJECT STRUCTURE MAP (for context - do not analyze the map itself):\n"
        "{tree_map}\n\n"
        "Analyze the following {file_count} file(s) from the layer "
        "'{layer}':\n\n{files_block}",
    ),
])


def format_files_block(batch: list[SourceFile]) -> str:
    """Concatenate a batch of files with unmistakable header lines.

    The '=== FILE: path ===' separators tell the model exactly where one
    file ends and the next begins - crucial when several files share one
    request.
    """
    parts = []
    for f in batch:
        parts.append(f"=== FILE: {f.path} ===\n{f.content}\n=== END FILE ===")
    return "\n\n".join(parts)


def _run_batch_group(
    model: str,
    model_batches: list[list[SourceFile]],
    tree_map: str,
    tracker: UsageTracker,
) -> tuple[list[FileAnalysis], list[dict]]:
    """Send one group of batches to one model; return (successes, failures).

    Each failure record keeps the actual batch object (under '_batch') so a
    caller can resend it to a different model.
    """
    llm = _build_llm(model)
    # include_raw=True gives us BOTH the validated object and the raw
    # response - the raw part carries the real token counts we track.
    chain = BATCH_PROMPT | llm.with_structured_output(
        BatchAnalysis, include_raw=True
    )

    inputs = [
        {
            "file_count": len(batch),
            "layer": batch[0].layer if batch else "mixed",
            "tree_map": tree_map,
            "files_block": format_files_block(batch),
        }
        for batch in model_batches
    ]

    # return_exceptions=True is the resilience switch: a batch that fails
    # even after the client's automatic retries comes back as an
    # Exception object instead of crashing the whole run.
    results = chain.batch(
        inputs,
        config={"max_concurrency": config.MAX_CONCURRENCY},
        return_exceptions=True,
    )

    analyses: list[FileAnalysis] = []
    failures: list[dict] = []

    for batch, result in zip(model_batches, results):
        batch_files = [f.path for f in batch]

        if isinstance(result, Exception):
            logger.error("Batch failed (%s...): %s", batch_files[0], result)
            failures.append({"files": batch_files, "error": str(result),
                             "_batch": batch})
            continue

        tracker.record(model, result.get("raw"))

        parsed = result.get("parsed")
        if parsed is None:
            # The model answered, but not in the required JSON shape.
            logger.error(
                "Batch response failed schema validation (%s...)", batch_files[0]
            )
            failures.append({
                "files": batch_files,
                "error": f"schema validation failed: {result.get('parsing_error')}",
                "_batch": batch,
            })
            continue

        # Normalize any backslashes the model may have echoed back, so
        # paths always match our canonical forward-slash form.
        for file_analysis in parsed.files:
            file_analysis.file_path = file_analysis.file_path.replace("\\", "/")
        analyses.extend(parsed.files)

    return analyses, failures


def analyze_batches(
    batches: list[list[SourceFile]], tree_map: str
) -> tuple[list[FileAnalysis], dict]:
    """Run the 'map' phase with per-layer model routing.

    Resilience detail: we run with temperature 0, which makes model output
    deterministic - so if a batch fails once on the fast model, retrying it
    on the SAME model will fail the exact same way forever. Instead, failed
    fast-model batches are escalated to the smart model for one retry.
    Only batches that fail even there are reported as failures.

    Returns (all per-file analyses, run statistics including token usage,
    estimated cost, and any failed batches).
    """
    _require_api_key()
    tracker = UsageTracker()
    analyses: list[FileAnalysis] = []
    all_failures: list[dict] = []

    # ---- Group the batches by which model should handle them --------------
    # (Each batch contains files from a single layer, so the routing
    #  decision is per batch: look at the layer, pick the model.)
    batches_by_model: dict[str, list[list[SourceFile]]] = {}
    for batch in batches:
        model = config.model_for_layer(batch[0].layer if batch else "other")
        batches_by_model.setdefault(model, []).append(batch)

    for model, model_batches in batches_by_model.items():
        layers = sorted({b[0].layer for b in model_batches})
        logger.info(
            "Sending %d batch(es) to %s (layers: %s)",
            len(model_batches), model, ", ".join(layers),
        )
        ok, failures = _run_batch_group(model, model_batches, tree_map, tracker)
        analyses.extend(ok)

        # ---- Escalation: retry fast-model failures on the smart model -----
        retryable = [f for f in failures if model != config.SMART_MODEL]
        terminal = [f for f in failures if model == config.SMART_MODEL]

        if retryable:
            logger.info(
                "Escalating %d failed batch(es) to %s for retry",
                len(retryable), config.SMART_MODEL,
            )
            retry_ok, retry_failures = _run_batch_group(
                config.SMART_MODEL, [f["_batch"] for f in retryable],
                tree_map, tracker,
            )
            analyses.extend(retry_ok)
            terminal.extend(retry_failures)

        all_failures.extend(terminal)

    # The '_batch' field was only needed internally for escalation - strip
    # it before the failure records go into the output JSON.
    for f in all_failures:
        f.pop("_batch", None)

    stats = tracker.summary()
    stats["failed_batches"] = all_failures
    logger.info(
        "Received structured analysis for %d files "
        "(%d batch failure(s), estimated cost so far: $%s)",
        len(analyses), len(all_failures), stats["total_estimated_cost_usd"],
    )
    return analyses, stats


# ---------------------------------------------------------------------------
# Prompt for the whole-project ("reduce") overview
# ---------------------------------------------------------------------------

OVERVIEW_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a software architect writing an executive summary of a "
        "codebase. You will receive short per-file summaries produced during "
        "a detailed review, plus aggregate complexity statistics. Synthesize "
        "them into a clear, accurate project overview. Do not invent "
        "features that are not supported by the summaries.",
    ),
    (
        "human",
        "Project: {project_name}\n\n"
        "Aggregate statistics:\n{stats_block}\n\n"
        "Per-file summaries (grouped by layer):\n{summaries_block}",
    ),
])


def generate_overview(
    project_name: str,
    analyses: list[FileAnalysis],
    stats_block: str,
    map_phase_stats: dict,
) -> tuple[ProjectOverview, dict]:
    """Run the 'reduce' phase: one premium-model call over the summaries.

    The overview requires cross-cutting judgement, so it always uses the
    SMART model regardless of routing. Returns the overview plus the
    combined usage statistics for the whole run.
    """
    _require_api_key()
    tracker = UsageTracker()
    llm = _build_llm(config.SMART_MODEL)
    chain = OVERVIEW_PROMPT | llm.with_structured_output(
        ProjectOverview, include_raw=True
    )

    # Group the one-line summaries by layer so the model sees an organized
    # picture ("here are all the controllers... here are all the services...")
    by_layer: dict[str, list[str]] = {}
    for a in analyses:
        by_layer.setdefault(a.layer, []).append(f"- {a.file_path}: {a.summary}")

    summaries_block = "\n\n".join(
        f"[{layer}]\n" + "\n".join(lines) for layer, lines in sorted(by_layer.items())
    )

    logger.info("Generating project-level overview from per-file summaries...")
    result = chain.invoke({
        "project_name": project_name,
        "stats_block": stats_block,
        "summaries_block": summaries_block,
    })

    tracker.record(config.SMART_MODEL, result.get("raw"))
    overview = result.get("parsed")
    if overview is None:
        raise ValueError(
            f"Overview response failed schema validation: {result.get('parsing_error')}"
        )

    # Merge this call's usage into the running totals from the map phase.
    merged = _merge_usage(map_phase_stats, tracker.summary())
    return overview, merged


def _merge_usage(a: dict, b: dict) -> dict:
    """Combine two usage summaries into one (models added up key by key)."""
    merged_models: dict[str, dict] = {}
    for source in (a.get("usage_by_model", {}), b.get("usage_by_model", {})):
        for model, entry in source.items():
            target = merged_models.setdefault(
                model, {"calls": 0, "input_tokens": 0, "output_tokens": 0}
            )
            for key in ("calls", "input_tokens", "output_tokens"):
                target[key] += entry.get(key, 0)
            if "estimated_cost_usd" in entry:
                target["estimated_cost_usd"] = round(
                    target.get("estimated_cost_usd", 0.0) + entry["estimated_cost_usd"], 4
                )
    total = round(
        a.get("total_estimated_cost_usd", 0) + b.get("total_estimated_cost_usd", 0), 4
    )
    return {
        "usage_by_model": merged_models,
        "total_estimated_cost_usd": total,
        "failed_batches": a.get("failed_batches", []),
    }
