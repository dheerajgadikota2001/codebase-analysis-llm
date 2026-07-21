"""
Codebase Analysis using LLM - entry point.

Run the whole pipeline with:

    python main.py

Useful options:

    python main.py --dry-run          # no API key needed: runs ingestion,
                                      # metrics and batching only, and writes
                                      # a report without the LLM sections
    python main.py --repo-url <url>   # analyze a different repository
    python main.py --output out.json  # choose the output file location

The pipeline stages (see analyzer/pipeline.py for the full picture):

    clone repo -> load files -> compute metrics -> pack batches
        -> LLM per-file analysis -> LLM project overview -> write JSON
"""

import argparse
import sys

# Load environment variables (like ANTHROPIC_API_KEY) from a local .env file
# if one exists. This lets users keep their key out of the shell history.
from dotenv import load_dotenv

load_dotenv()

from analyzer import config, log                 # noqa: E402
from analyzer.pipeline import build_pipeline     # noqa: E402


def parse_args() -> argparse.Namespace:
    """Define and read the command-line options."""
    parser = argparse.ArgumentParser(
        description="Analyze a codebase and extract structured knowledge using an LLM."
    )
    parser.add_argument(
        "--repo-url",
        default=config.DEFAULT_REPO_URL,
        help="Git URL of the repository to analyze.",
    )
    parser.add_argument(
        "--clone-dir",
        default=config.DEFAULT_CLONE_DIR,
        help="Local folder to clone the repository into.",
    )
    parser.add_argument(
        "--output",
        default=config.DEFAULT_OUTPUT_FILE,
        help="Path of the JSON file to write the extracted knowledge to.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run every stage except the LLM calls (no API key required).",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Ignore previously cached analyses and re-analyze every file.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    # Switch on timestamped, level-tagged logging for the whole run.
    log.configure()

    # Build the LangGraph pipeline and kick it off with our initial state.
    pipeline = build_pipeline()
    final_state = pipeline.invoke(
        {
            "repo_url": args.repo_url,
            "clone_dir": args.clone_dir,
            "output_path": args.output,
            "dry_run": args.dry_run,
            "use_cache": not args.no_cache,
        }
    )

    # ---- End-of-run summary: what happened, how long, how much ------------
    print("\nDone. Extracted knowledge saved to:", args.output)

    timings = final_state.get("stage_timings") or {}
    if timings:
        total = round(sum(timings.values()), 2)
        print(f"Total pipeline time: {total}s "
              f"({', '.join(f'{k}: {v}s' for k, v in timings.items())})")

    usage = final_state.get("llm_stats") or {}
    if usage.get("usage_by_model"):
        for model, u in usage["usage_by_model"].items():
            print(f"LLM usage [{model}]: {u['calls']} calls, "
                  f"{u['input_tokens']:,} in / {u['output_tokens']:,} out tokens"
                  + (f", ~${u['estimated_cost_usd']}" if "estimated_cost_usd" in u else ""))
        print(f"Estimated total cost: ~${usage.get('total_estimated_cost_usd', 0)}")
    if usage.get("failed_batches"):
        print(f"WARNING: {len(usage['failed_batches'])} batch(es) failed - "
              "details in the output JSON under run_stats.llm_usage.failed_batches")

    if args.dry_run:
        print("(dry run: LLM sections are empty - run without --dry-run "
              "and a valid API key to produce the full analysis)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
