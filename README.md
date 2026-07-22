# Codebase Analysis using LLM

A Python program that analyzes the [spring-rest-sakila](https://github.com/codejsha/spring-rest-sakila) codebase, extracts structured knowledge with Claude (Anthropic), and writes the result to a machine-readable JSON file.

Built with **LangChain** (LLM integration, Java-aware code splitting, structured output) and **LangGraph** (pipeline orchestration).

## At a glance

**What it does:** point it at a Git repository, run one command, and it produces a structured JSON "map" of the codebase: what the project is, what every file does, the key methods with plain-English descriptions, and where the complexity lives.

**How, in one paragraph:** the program clones the repo, reads all 188 Java files, groups them into small token-safe batches, and sends each batch to an LLM with a strict response schema (so the output is always valid JSON, never free-form text). Extracted facts are then mechanically fact-checked against the real source code, results are cached by content hash so re-runs only pay for changed files, and a final LLM pass writes the project-level overview.

**Results on the target repo:**

| | |
|---|---|
| Files analyzed | 188 / 188 |
| Methods extracted & described | 297 |
| Extraction accuracy (mechanically verified against source) | 96.6% |
| Cost of a full run | ~$0.85 |
| Cost of an unchanged re-run (content-hash cache) | ~$0.06 |
| Offline tests (no API key needed) | 21 passing |

**Run it:** `pip install -r requirements.txt`, put an API key in `.env`, then `python main.py`. No key? `python main.py --dry-run` exercises everything except the LLM calls, free. Full details below.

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

**1. Ingest.** It downloads the repository (`git clone`) and reads every `.java` file under `src/main/java`. Each file gets labeled with its role (controller, service, repository, dto, and so on), worked out from its folder path.

**2. Metrics (plain Python, no LLM).** It counts things about every file: lines of code, number of methods, how deeply the code nests, and how many branching points it has (the basis of cyclomatic complexity). Principle: never ask an AI to count; code counts, the AI later *comments* on the numbers.

**3. Check cache (don't pay twice).** Every file's content gets a fingerprint (SHA-256 hash). If a file was already analyzed on a previous run and hasn't changed, its saved analysis is loaded from disk for free. Only new or edited files go to the LLM. In practice: first run ~$0.85, unchanged re-run ~$0.06 and seconds instead of minutes. Disable with `--no-cache`.

**4. Plan batches (staying under token limits).** The whole repo doesn't fit in one AI request, so files are packed into small batches. Each batch stays under a token budget (~12k estimated tokens, using the standard ~4 characters-per-token rule with a safety margin), holds at most 12 files (so the *response* can't overflow either), and only contains files of the same role, so focused requests give more accurate answers. If a single file were ever too big for one request, a Java-aware splitter cuts it at class/method boundaries as a fallback.

**5. Analyze (the LLM reads the code).** Each batch goes to Claude with strict instructions and a **required response format**: a Pydantic schema is bound to the model (`with_structured_output`), so the reply is always valid JSON in exactly our shape: a summary, key methods with signatures and plain-English descriptions, and noteworthy observations for every file. Three cost/quality features are built in:

- *Model routing*: simple, repetitive files (DTOs, entities, mappers, about half the repo) go to the cheaper model (Haiku); files with real business logic (controllers, services, security) go to the stronger model (Sonnet). Roughly halves the cost without hurting quality.
- *Project map in every prompt*: each request includes a compact map of the repo's folder structure, so the model reading `ActorController.java` already knows `ActorService.java` exists next door and can explain how they connect.
- *Failures don't crash the run*: a batch that keeps failing is logged and recorded in the output (with its file list). If a cheap-model batch fails validation, it's automatically retried on the stronger model before being declared failed.

Fresh results are saved to the cache for future runs, and every response's real token count is recorded for the cost report.

**6. Verify (fact-check the AI).** LLMs can make things up, so everything mechanically checkable gets mechanically checked: every method the LLM claims to have found is searched for in the actual source file. The output includes the verification rate (96.6% on this repo) plus a list of unconfirmed items for human review. (A few "unconfirmed" ones are legitimate: for example, Lombok generates some methods at compile time, so they never appear in the source text.)

**7. Overview (zoom out).** One final LLM call reads all the per-file *summaries* (not the raw code, far cheaper) plus the aggregate metrics, and writes the project-level story: purpose, architecture, tech stack, main features, noteworthy aspects.

**8. Write output.** Everything is combined into one JSON document: `output/analysis_output.json`. It includes the analysis itself, the verification results, the complexity metrics, and the run's own stats (how long each stage took, tokens used per model, estimated dollar cost). Alongside it, the same content is rendered as a human-readable Markdown report, **`output/ANALYSIS_REPORT.md`**, organized by layer with summaries, method tables, and per-file confidence, so people can read the results like a document while machines consume the JSON. One source of truth, two presentations.

Progress is reported through Python's `logging` library (timestamps + severity + stage name on every line), and the run ends with a printed summary of total time, tokens, and estimated cost.

## Setup and usage

Requirements: Python 3.10+, git, and an API key from any supported provider.

The pipeline is **provider-agnostic**: set `LLM_PROVIDER` in `.env` to `anthropic` (Claude, paid), `gemini` (Google AI Studio, free tier), or `openai` (any OpenAI-compatible endpoint, which defaults to NVIDIA NIM's free hosted models: Llama, Qwen, DeepSeek, etc.). All model construction goes through one factory function, so swapping providers requires zero code changes; per-provider defaults for models and request concurrency are chosen automatically (free tiers get lower concurrency to respect their rate limits).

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

Tip: run `python main.py` twice: the second run completes in seconds with zero API calls, because every unchanged file is served from the content-hash cache.

**Bonus: ask questions about the codebase.** Once the analysis exists, `ask.py` demonstrates what the extracted knowledge enables: plain-English Q&A grounded in the pipeline's output (the summaries fit in one context window, so no vector store is needed at this scale):

```bash
python ask.py "Which files handle payments?"
python ask.py "How does authentication work in this project?"
```

Run the test suite (fully offline, no API key or tokens):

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
      "extraction_confidence": { "score_percent": 100.0,
                                 "basis": "4 of 4 extracted methods confirmed in source" },
      "metrics": { "lines_of_code": ..., "method_count": ..., "max_nesting_depth": ...,
                   "decision_points": ..., "complexity_rating": "low|moderate|high" }
    }
  ]
}
```

## Best practices applied

- **Token-limit safety by design**: batching against an explicit budget plus a code-aware splitter fallback means no request can exceed the context window, regardless of repo size.
- **Structured, machine-readable output**: Pydantic schemas are enforced at the model level (`with_structured_output`), not hoped for in a prompt; every response is validated before it is accepted, with automatic retries on failure.
- **Right tool for each job**: deterministic facts (line counts, complexity signals) come from plain Python; only judgement calls (what code means, what's noteworthy) go to the LLM.
- **Map-reduce over summaries**: the project overview is generated from distilled per-file summaries rather than raw source, cutting the final call from ~40k tokens of code to a few thousand tokens of knowledge.
- **Deterministic LLM settings**: temperature 0 for repeatable extraction.
- **Cost/latency control**: layer-grouped batching cuts ~190 potential API calls to ~20; model routing sends the ~50% boilerplate files to a model 3x cheaper; bounded concurrency (4) speeds up the run while respecting rate limits.
- **Observability**: structured logging with timestamps and severity levels; per-stage timings and real (not estimated) token usage per model, converted to a dollar figure, published in both the console summary and the output JSON.
- **Resilience**: one failed batch is logged and recorded (with the affected files listed in the output for follow-up) rather than crashing the run; combined with caching, an interrupted run resumes where it left off.
- **Offline test suite**: 20 pytest tests prove the deterministic stages (metrics, batching, cache, verification) without burning a single token.
- **Self-verifying output**: extracted method names are mechanically confirmed against the real source, and the accuracy rate is published in the output, a built-in evaluation harness instead of blind trust in the LLM.
- **Per-entry confidence scores**: every file entry carries its own `extraction_confidence`: the share of that file's claims that were mechanically confirmed (with an explicit "nothing checkable" state instead of a misleading 100%). A consumer can filter or human-review low-confidence entries rather than trusting all output equally.
- **Incremental, resumable analysis**: content-hash caching means re-runs only pay for changed files; an interrupted run loses only its in-flight batches, since completed files are already cached.
- **Secrets hygiene**: the API key lives in a git-ignored `.env`; the code fails early with a clear message if it's missing.
- **Reproducibility for reviewers**: `--dry-run` exercises the whole non-LLM pipeline with zero cost and no key.

## Assumptions and limitations

- **Scope**: only `src/main/java` is analyzed. Tests, Gradle build scripts, SQL seed files, and CI config are deliberately excluded to keep the analysis focused on application logic and the API cost proportionate. The pipeline would handle them with a one-line config change (`INCLUDE_EXTENSIONS` / `SOURCE_ROOT`).
- **Token estimation** uses the ~4 characters/token heuristic rather than an exact tokenizer call per file; the batch budget carries a large safety margin, so this trades a little precision for zero extra API calls.
- **Layer classification** relies on the repo's package naming conventions. For codebases with less consistent structure, the fallback layer is `other`, so analysis still works, grouping is just less thematic.
- **Complexity metrics** are pragmatic heuristics (regex-based method detection, brace-depth nesting), not a full parser. They are meant as directional signals; a production version could swap in `tree-sitter` or `javalang` for exact AST-based measurement.
- **Verification covers what is mechanically checkable**: method *names* are confirmed against source; free-text descriptions and summaries are validated for structure but their semantic accuracy still relies on the model. Name matching is text-based (not AST-based), so compile-time-generated methods (Lombok, MapStruct) may appear as "unverified"; they are listed for human review rather than hidden.

## Considered and rejected (and why)

- **Anthropic prompt caching**: pays off when the same large prefix repeats across calls. Here the repeated prefix (system prompt + tree map) is small and the large payload (source code) is different in every call, so savings would be minimal. The content-hash cache is strictly stronger for this workload: 100% saved on unchanged files vs ~90% on repeated prefixes.
- **Batch API (50% discount)**: real savings, but results arrive asynchronously (up to 24h), which is the wrong trade-off for an interactive analysis tool. Right choice for scheduled nightly re-analysis of many repos.
- **Minified JSON output**: structured output via tool-calling already avoids markdown/prose overhead; minifying the saved file would only hurt human readability.

## Possible extensions

Checkpointing per LangGraph node for resume-after-failure on very large repos; embedding the per-file summaries into a vector store to enable natural-language Q&A over the codebase (RAG); extending the verification harness into a full evals suite with ground-truth scoring across model versions; AST-based parsing (`tree-sitter`) for exact signature verification and complexity measurement.
