"""
The pipeline itself, wired together as a LangGraph state graph.

The analysis is a sequence of clearly-separated stages:

    ingest -> metrics -> check_cache -> plan_batches -> analyze
           -> verify -> overview -> write_output

Each stage is a LangGraph *node*: a plain function that receives the shared
state, does one job, and returns the fields it updated. Modeling the flow as
an explicit graph (rather than one long script) buys us three things:

  - each stage can be developed and tested on its own,
  - the run's progress is observable stage by stage,
  - adding retries, checkpoints, or a resume-from-here feature later means
    changing the graph, not rewriting the logic.

In --dry-run mode the two LLM stages are skipped, so anyone can verify the
ingestion, metrics, and batching logic without an API key or any cost.
"""

import datetime
import functools
import json
import time
from pathlib import Path
from typing import Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from . import cache, chunking, config, llm_analyzer, metrics, repo_loader, report, verify
from .log import get_logger
from .schemas import FileAnalysis, ProjectOverview, SourceFile

logger = get_logger(__name__)


def timed(node_fn):
    """Decorator: measure how long a pipeline stage takes and record it.

    Each stage's duration lands in state['stage_timings'], which ends up in
    the output JSON - so every run documents its own performance profile.
    """
    @functools.wraps(node_fn)
    def wrapper(state):
        started = time.perf_counter()
        updates = node_fn(state)
        elapsed = round(time.perf_counter() - started, 2)

        timings = dict(state.get("stage_timings") or {})
        timings[node_fn.__name__.removesuffix("_node")] = elapsed
        updates["stage_timings"] = timings

        logger.info("Stage '%s' finished in %.2fs",
                    node_fn.__name__.removesuffix("_node"), elapsed)
        return updates
    return wrapper


# ---------------------------------------------------------------------------
# The shared state that flows through the graph
# ---------------------------------------------------------------------------

class PipelineState(TypedDict, total=False):
    """One typed dictionary carries everything from stage to stage."""

    # Inputs (set once at the start)
    repo_url: str
    clone_dir: str
    output_path: str
    dry_run: bool
    use_cache: bool

    # Produced along the way
    repo_dir: str                       # where the clone actually lives
    files: list[SourceFile]             # loaded source files + metrics
    cached_analyses: list[FileAnalysis] # analyses reused from earlier runs
    files_to_analyze: list[SourceFile]  # files that still need the LLM
    batches: list[list[SourceFile]]     # token-budgeted groups of files
    tree_map: str                       # compact folder map given to the LLM
    analyses: list[FileAnalysis]        # LLM's per-file knowledge
    llm_stats: dict                     # token usage, cost, failed batches
    verification: dict                  # mechanical fact-check results
    confidence_by_file: dict            # per-file extraction confidence scores
    overview: Optional[ProjectOverview] # LLM's whole-project summary
    stage_timings: dict                 # seconds spent in each stage


# ---------------------------------------------------------------------------
# Graph nodes - each one is a single pipeline stage
# ---------------------------------------------------------------------------

@timed
def ingest_node(state: PipelineState) -> PipelineState:
    """Stage 1: clone the repository and load its source files."""
    repo_dir = repo_loader.clone_repository(state["repo_url"], state["clone_dir"])
    files = repo_loader.load_source_files(repo_dir)
    # Build the compact folder map once - every LLM request will include it
    # so the model always sees where each file sits in the project.
    tree_map = repo_loader.build_tree_map(files)
    return {"repo_dir": str(repo_dir), "files": files, "tree_map": tree_map}


@timed
def metrics_node(state: PipelineState) -> PipelineState:
    """Stage 2: compute deterministic complexity metrics (no LLM)."""
    metrics.measure_all(state["files"])
    return {"files": state["files"]}


@timed
def check_cache_node(state: PipelineState) -> PipelineState:
    """Stage 3: reuse analyses from earlier runs where the code is unchanged.

    Files whose content fingerprint already has a saved analysis are loaded
    from disk for free; only new or modified files continue to the LLM.
    """
    if not state.get("use_cache", True):
        logger.info("Caching disabled (--no-cache)")
        return {"cached_analyses": [], "files_to_analyze": state["files"]}

    cached, remaining = cache.load_cached(state["files"])
    return {"cached_analyses": cached, "files_to_analyze": remaining}


@timed
def plan_batches_node(state: PipelineState) -> PipelineState:
    """Stage 4: pack the not-yet-analyzed files into token-budgeted batches."""
    batches = chunking.build_batches(state["files_to_analyze"])
    return {"batches": batches}


@timed
def analyze_node(state: PipelineState) -> PipelineState:
    """Stage 5 (LLM 'map'): extract structured knowledge from every batch.

    The result is the cached analyses plus the fresh ones; fresh ones are
    written to the cache so the *next* run can skip them too.
    """
    cached = state.get("cached_analyses") or []

    if state.get("dry_run"):
        logger.info("Dry run - skipping LLM analysis stage")
        return {"analyses": cached, "llm_stats": {}}

    if not state["batches"]:
        # Every single file was already cached - nothing to pay for today.
        logger.info("All files served from cache - no LLM calls needed")
        return {"analyses": cached, "llm_stats": {}}

    fresh, stats = llm_analyzer.analyze_batches(state["batches"], state["tree_map"])
    if state.get("use_cache", True):
        cache.save_to_cache(fresh, state["files"])
    return {"analyses": cached + fresh, "llm_stats": stats}


@timed
def verify_node(state: PipelineState) -> PipelineState:
    """Stage 6: mechanically fact-check the LLM's output against the source."""
    verification, confidence_by_file = verify.verify_analyses(
        state.get("analyses") or [], state["files"]
    )
    return {"verification": verification, "confidence_by_file": confidence_by_file}


@timed
def overview_node(state: PipelineState) -> PipelineState:
    """Stage 7 (LLM 'reduce'): produce the project-level overview."""
    if state.get("dry_run"):
        logger.info("Dry run - skipping LLM overview stage")
        return {"overview": None}

    if not state.get("analyses"):
        # Nothing survived the analysis stage (e.g. no credits, network down)
        # - there is nothing to summarize, so skip instead of failing.
        logger.warning("No per-file analyses available - skipping overview")
        return {"overview": None}

    # Same resilience rule as the map phase: if this one call fails even
    # after automatic retries, record the error and still deliver whatever
    # the run DID produce, rather than crashing at the last step.
    try:
        overview, combined_stats = llm_analyzer.generate_overview(
            project_name=state["repo_url"].rstrip("/").split("/")[-1].removesuffix(".git"),
            analyses=state["analyses"],
            stats_block=_format_stats(state["files"]),
            map_phase_stats=state.get("llm_stats") or {},
        )
        return {"overview": overview, "llm_stats": combined_stats}
    except Exception as error:
        logger.error("Overview generation failed: %s", error)
        stats = dict(state.get("llm_stats") or {})
        stats["overview_error"] = str(error)
        return {"overview": None, "llm_stats": stats}


@timed
def write_output_node(state: PipelineState) -> PipelineState:
    """Stage 8: assemble everything into the final JSON file, plus a
    human-readable Markdown version of the same content."""
    output_path = Path(state["output_path"])
    output_path.parent.mkdir(parents=True, exist_ok=True)

    assembled = _assemble_report(state)
    output_path.write_text(json.dumps(assembled, indent=2), encoding="utf-8")
    logger.info("Structured output written to %s", output_path)

    # Same information, formatted for people: ANALYSIS_REPORT.md next to
    # the JSON. Generated from the assembled report - never computed twice.
    report.write_report(assembled, str(output_path.with_name("ANALYSIS_REPORT.md")))
    return {}


# ---------------------------------------------------------------------------
# Helpers for building the final report
# ---------------------------------------------------------------------------

def _format_stats(files: list[SourceFile]) -> str:
    """Summarize the deterministic metrics into a few readable lines."""
    total_lines = sum(f.metrics.lines_of_code for f in files if f.metrics)
    total_methods = sum(f.metrics.method_count for f in files if f.metrics)
    high = [f.path for f in files if f.metrics and f.metrics.complexity_rating == "high"]

    lines = [
        f"- Total files analyzed: {len(files)}",
        f"- Total lines of code: {total_lines:,}",
        f"- Total methods (approx.): {total_methods:,}",
        f"- Files rated high complexity: {len(high)}",
    ]
    for path in high[:10]:  # list at most 10, keep the prompt small
        lines.append(f"  - {path}")
    return "\n".join(lines)


def _assemble_report(state: PipelineState) -> dict:
    """Merge LLM knowledge and deterministic metrics into one JSON document.

    The layout mirrors the assignment's requirements:
      - project overview (purpose, architecture, tech stack, ...)
      - per-file knowledge (summary, key methods with signatures, ...)
      - complexity metrics, both aggregated and per file
    """
    files = state["files"]
    analyses = state.get("analyses") or []
    overview = state.get("overview")

    # Index the metrics by file path so we can join them with the LLM output.
    metrics_by_path = {f.path: f.metrics for f in files}

    confidence_by_file = state.get("confidence_by_file") or {}

    file_entries = []
    for analysis in sorted(analyses, key=lambda a: a.file_path):
        entry = analysis.model_dump()
        m = metrics_by_path.get(analysis.file_path.split("#chunk-")[0])
        entry["metrics"] = m.model_dump() if m else None
        # Attach the per-file confidence score, so every entry carries its
        # own "how much of this was mechanically confirmed" signal.
        entry["extraction_confidence"] = confidence_by_file.get(analysis.file_path)
        file_entries.append(entry)

    # Aggregate statistics computed from the deterministic metrics.
    complexity_summary = {
        "total_files": len(files),
        "total_lines_of_code": sum(f.metrics.lines_of_code for f in files if f.metrics),
        "total_methods": sum(f.metrics.method_count for f in files if f.metrics),
        "files_by_layer": _count_by_layer(files),
        "files_by_complexity": _count_by_rating(files),
        "most_complex_files": [
            {"path": f.path, **f.metrics.model_dump()}
            for f in sorted(
                (f for f in files if f.metrics),
                key=lambda f: f.metrics.decision_points,
                reverse=True,
            )[:10]
        ],
    }

    return {
        "analysis_metadata": {
            "repository": state["repo_url"],
            "analyzed_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "llm_models": (
                None if state.get("dry_run")
                else {"provider": config.PROVIDER,
                      "smart": config.SMART_MODEL, "fast": config.FAST_MODEL,
                      "routing": "boilerplate layers -> fast model, logic layers -> smart model"}
            ),
            "dry_run": bool(state.get("dry_run")),
            "scope": f"{config.SOURCE_ROOT} (main application code only)",
        },
        "run_stats": {
            "stage_timings_seconds": state.get("stage_timings") or {},
            "llm_usage": state.get("llm_stats") or {},
        },
        "project_overview": overview.model_dump() if overview else None,
        "verification": state.get("verification"),
        "complexity_summary": complexity_summary,
        "files": file_entries,
    }


def _count_by_layer(files: list[SourceFile]) -> dict:
    counts: dict[str, int] = {}
    for f in files:
        counts[f.layer] = counts.get(f.layer, 0) + 1
    return dict(sorted(counts.items()))


def _count_by_rating(files: list[SourceFile]) -> dict:
    counts: dict[str, int] = {}
    for f in files:
        if f.metrics:
            counts[f.metrics.complexity_rating] = counts.get(f.metrics.complexity_rating, 0) + 1
    return dict(sorted(counts.items()))


# ---------------------------------------------------------------------------
# Wiring the graph together
# ---------------------------------------------------------------------------

def build_pipeline():
    """Assemble the eight stages into a runnable LangGraph graph."""
    graph = StateGraph(PipelineState)

    # Register every stage as a node...
    graph.add_node("ingest", ingest_node)
    graph.add_node("metrics", metrics_node)
    graph.add_node("check_cache", check_cache_node)
    graph.add_node("plan_batches", plan_batches_node)
    graph.add_node("analyze", analyze_node)
    graph.add_node("verify", verify_node)
    graph.add_node("overview", overview_node)
    graph.add_node("write_output", write_output_node)

    # ...and connect them in execution order.
    graph.add_edge(START, "ingest")
    graph.add_edge("ingest", "metrics")
    graph.add_edge("metrics", "check_cache")
    graph.add_edge("check_cache", "plan_batches")
    graph.add_edge("plan_batches", "analyze")
    graph.add_edge("analyze", "verify")
    graph.add_edge("verify", "overview")
    graph.add_edge("overview", "write_output")
    graph.add_edge("write_output", END)

    return graph.compile()
