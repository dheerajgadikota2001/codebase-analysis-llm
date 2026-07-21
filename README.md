# Codebase Analysis using LLM

A Python program that analyzes the [spring-rest-sakila](https://github.com/codejsha/spring-rest-sakila) codebase, extracts structured knowledge with Claude (Anthropic), and writes the result to a machine-readable JSON file.

Built with **LangChain** (LLM integration, Java-aware code splitting, structured output) and **LangGraph** (pipeline orchestration).

## How it works

The analysis runs as an explicit eight-stage pipeline, modeled as a LangGraph state graph:

```
 ingest ──> metrics ──> check_cache ──> plan_batches ──> analyze
 (clone     (complexity  (reuse results   (token-budget   (LLM "map":
  + load     numbers,     for unchanged    batching,       per-file
  files)     no LLM)      files - free)    layer-grouped)  knowledge)

        ──> verify ──> overview ──> write_output
            (fact-check   (LLM "reduce":    (final JSON
             LLM output    project-level     report)
             vs source)    summary)
```

**1. Ingest** — clones the repo (shallow, `--depth 1`) and loads every `.java` file under `src/main/java`. Each file's architectural layer (controller / service / repository / entity / dto / …) is inferred from its package path, which the target repo follows very consistently.

**2. Metrics (deterministic, no LLM)** — lines of code, method counts, brace-nesting depth, and decision points (if/for/while/case/catch/ternary — the basis of cyclomatic complexity) are computed with plain Python. Counting is a job for code, not a language model; the LLM later receives these numbers as grounded context instead of being asked to guess them.

**3. Check cache (incremental analysis)** — every file's content is fingerprinted with SHA-256. Files whose fingerprint already has a stored analysis (from a previous run, same model) are loaded from the local `cache/` folder for free; only new or changed files continue to the LLM. First run analyzes everything; an unchanged re-run makes **zero** API calls; after editing 3 files, only those 3 are re-analyzed. This mirrors the incremental-sync pattern used by production data-ingestion pipelines. Disable with `--no-cache`.

**4. Plan batches (token-limit handling)** — the ~190 files are packed into ~25–30 batches. Each batch stays under a configurable token budget (default 12k estimated tokens, using the standard ~4 chars/token heuristic with a safety margin) and contains files from the same layer, so every LLM request is small, focused, and thematically consistent. Any single file larger than the per-request limit is split on class/method boundaries using LangChain's Java-aware `RecursiveCharacterTextSplitter` — a safety net in this repo (largest file ≈ 380 lines), but it makes the pipeline robust for bigger codebases.

**5. Analyze (LLM "map" phase)** — one structured request per batch, run with bounded parallelism (`chain.batch`, max 4 concurrent). Three cost/quality features are built in:

- *Model routing*: batches from boilerplate layers (DTOs, entities, mappers, constants — 93 of the 188 files) go to the cheaper fast model (Haiku); batches with business logic (controllers, services, security) go to the smart model (Sonnet). Roughly halves the cost with no measurable quality loss on pattern-heavy code.
- *Project map in every prompt*: a compact folder-structure map (~78 lines) is included with each request, so when the model reads `ActorController.java` it already knows `ActorService.java` exists next door and can describe how the layers connect.
- *Graceful failures*: `return_exceptions=True` means a batch that fails even after automatic retries is logged and recorded in the output (with the affected file list) instead of crashing the run.

The Pydantic schema `BatchAnalysis` is bound to the model via `with_structured_output`, so Claude must reply in exactly that JSON shape; responses failing validation are recorded as failures, never silently accepted. Fresh results are written to the cache for future runs, and every response's real token counts are tracked for the cost report.

**6. Verify (self-checking the LLM)** — LLMs can hallucinate, so extracted facts that are mechanically checkable get mechanically checked: every method the LLM reported is searched for in the actual source file it was attributed to. The output JSON includes a verification rate (e.g. "96% of extracted methods confirmed in source") plus the list of unconfirmed items for human review — a small built-in evaluation harness. (Some legitimately unconfirmed items exist: e.g. Lombok's `@Builder` generates methods at compile time that never appear in source text.)

**7. Overview (LLM "reduce" phase)** — a single final call synthesizes the *per-file summaries* (not the raw code — that's the token-efficiency trick) plus the aggregate metrics into a project-level overview: purpose, architecture, tech stack, main features, and noteworthy aspects.

**8. Write output** — LLM knowledge, verification results, deterministic metrics, and run statistics (per-stage timings, real token usage per model, estimated dollar cost, any failed batches) are joined into one JSON document: `output/analysis_output.json`.

Progress is reported through Python's `logging` library (timestamps + severity + stage name on every line), and the run ends with a printed summary of total time, tokens, and estimated cost.

## Setup and usage

Requirements: Python 3.10+, git, and an API key from any supported provider.

The pipeline is **provider-agnostic**: set `LLM_PROVIDER` in `.env` to `anthropic` (Claude, paid), `gemini` (Google AI Studio, free tier), or `openai` (any OpenAI-compatible endpoint — defaults to NVIDIA NIM's free hosted models: Llama, Qwen, DeepSeek, etc.). All model construction goes through one factory function, so swapping providers requires zero code changes; per-provider defaults for models and request concurrency are chosen automatically (free tiers get lower concurrency to respect their rate limits).

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Choose a provider and provide its API key
cp .env.example .env        # then edit .env: set LLM_PROVIDER + paste your key

# 3. Run the full analysis (clones the repo automatically)
python main.py
```

The structured output lands in `output/analysis_output.json`.

Options:

```bash
python main.py --dry-run              # no API key needed: runs ingestion,
                                      # metrics and batching; LLM sections empty
python main.py --repo-url <git-url>   # analyze a different repository
python main.py --output my.json       # custom output location
python main.py --no-cache             # ignore cached analyses, re-analyze all
```

Tip: run `python main.py` twice — the second run completes in seconds with zero API calls, because every unchanged file is served from the content-hash cache.

Run the test suite (fully offline — no API key, no tokens):

```bash
pytest
```

20 tests cover the metrics, layer classification, token batching, oversized-file splitting, tree map, cache round-trips/invalidation, and the verification harness (including that it catches a deliberately hallucinated method).

## Output format

```jsonc
{
  "analysis_metadata":  { "repository": "...", "analyzed_at": "...", "llm_models": {...}, "scope": "..." },
  "run_stats":          { "stage_timings_seconds": {...},
                          "llm_usage": { "usage_by_model": {...}, "total_estimated_cost_usd": ...,
                                         "failed_batches": [...] } },
  "project_overview":   { "purpose": "...", "architecture": "...", "tech_stack": [...],
                          "main_features": [...], "noteworthy_aspects": [...] },
  "verification":       { "methods_extracted": ..., "methods_verified": ...,
                          "verification_rate_percent": ..., "unverified_methods": [...] },
  "complexity_summary": { "total_files": 188, "total_lines_of_code": ...,
                          "files_by_layer": {...}, "files_by_complexity": {...},
                          "most_complex_files": [...] },
  "files": [
    {
      "file_path": "src/main/java/.../CustomerController.java",
      "layer": "controller",
      "summary": "...",
      "key_methods": [ { "name": "...", "signature": "...", "description": "..." } ],
      "noteworthy": [ "..." ],
      "metrics": { "lines_of_code": ..., "method_count": ..., "max_nesting_depth": ...,
                   "decision_points": ..., "complexity_rating": "low|moderate|high" }
    }
  ]
}
```

## Best practices applied

- **Token-limit safety by design**: batching against an explicit budget plus a code-aware splitter fallback means no request can exceed the context window, regardless of repo size.
- **Structured, machine-readable output**: Pydantic schemas are enforced at the model level (`with_structured_output`), not hoped for in a prompt — every response is validated before it is accepted, with automatic retries on failure.
- **Right tool for each job**: deterministic facts (line counts, complexity signals) come from plain Python; only judgement calls (what code means, what's noteworthy) go to the LLM.
- **Map-reduce over summaries**: the project overview is generated from distilled per-file summaries rather than raw source, cutting the final call from ~40k tokens of code to a few thousand tokens of knowledge.
- **Deterministic LLM settings**: temperature 0 for repeatable extraction.
- **Cost/latency control**: layer-grouped batching cuts ~190 potential API calls to ~20; model routing sends the ~50% boilerplate files to a model 3x cheaper; bounded concurrency (4) speeds up the run while respecting rate limits.
- **Observability**: structured logging with timestamps and severity levels; per-stage timings and real (not estimated) token usage per model, converted to a dollar figure, published in both the console summary and the output JSON.
- **Resilience**: one failed batch is logged and recorded — with the affected files listed in the output for follow-up — rather than crashing the run; combined with caching, an interrupted run resumes where it left off.
- **Offline test suite**: 20 pytest tests prove the deterministic stages (metrics, batching, cache, verification) without burning a single token.
- **Self-verifying output**: extracted method names are mechanically confirmed against the real source, and the accuracy rate is published in the output — a built-in evaluation harness instead of blind trust in the LLM.
- **Incremental, resumable analysis**: content-hash caching means re-runs only pay for changed files; an interrupted run loses only its in-flight batches, since completed files are already cached.
- **Secrets hygiene**: the API key lives in a git-ignored `.env`; the code fails early with a clear message if it's missing.
- **Reproducibility for reviewers**: `--dry-run` exercises the whole non-LLM pipeline with zero cost and no key.

## Assumptions and limitations

- **Scope**: only `src/main/java` is analyzed. Tests, Gradle build scripts, SQL seed files, and CI config are deliberately excluded to keep the analysis focused on application logic and the API cost proportionate. The pipeline would handle them with a one-line config change (`INCLUDE_EXTENSIONS` / `SOURCE_ROOT`).
- **Token estimation** uses the ~4 characters/token heuristic rather than an exact tokenizer call per file; the batch budget carries a large safety margin, so this trades a little precision for zero extra API calls.
- **Layer classification** relies on the repo's package naming conventions. For codebases with less consistent structure, the fallback layer is `other` — analysis still works, grouping is just less thematic.
- **Complexity metrics** are pragmatic heuristics (regex-based method detection, brace-depth nesting), not a full parser. They are meant as directional signals; a production version could swap in `tree-sitter` or `javalang` for exact AST-based measurement.
- **Verification covers what is mechanically checkable**: method *names* are confirmed against source; free-text descriptions and summaries are validated for structure but their semantic accuracy still relies on the model. Name matching is text-based (not AST-based), so compile-time-generated methods (Lombok, MapStruct) may appear as "unverified" — they are listed for human review rather than hidden.

## Considered and rejected (and why)

- **Anthropic prompt caching**: pays off when the same large prefix repeats across calls. Here the repeated prefix (system prompt + tree map) is small and the large payload (source code) is different in every call, so savings would be minimal. The content-hash cache is strictly stronger for this workload: 100% saved on unchanged files vs ~90% on repeated prefixes.
- **Batch API (50% discount)**: real savings, but results arrive asynchronously (up to 24h), which is the wrong trade-off for an interactive analysis tool. Right choice for scheduled nightly re-analysis of many repos.
- **Minified JSON output**: structured output via tool-calling already avoids markdown/prose overhead; minifying the saved file would only hurt human readability.

## Possible extensions

Checkpointing per LangGraph node for resume-after-failure on very large repos; embedding the per-file summaries into a vector store to enable natural-language Q&A over the codebase (RAG); extending the verification harness into a full evals suite with ground-truth scoring across model versions; AST-based parsing (`tree-sitter`) for exact signature verification and complexity measurement.
