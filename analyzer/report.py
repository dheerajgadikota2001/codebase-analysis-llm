"""
Human-readable report: turn the JSON into a Markdown document.

The JSON output is the official machine-readable deliverable - perfect for
programs, tiring for people. This module reads that finished JSON and lays
the same information out as a Markdown report (ANALYSIS_REPORT.md) that
renders like a formatted article on GitHub: overview paragraphs, a stats
table, then one section per architectural layer with every file's summary,
methods, and confidence at a glance.

Design principle: one source of truth, multiple presentations. This module
never computes or invents anything - it only re-formats what the pipeline
already produced. No LLM calls, no cost, fully deterministic.
"""

from .log import get_logger

logger = get_logger(__name__)


def render_markdown(report: dict) -> str:
    """Convert the assembled report dictionary into a Markdown document."""
    lines: list[str] = []
    add = lines.append  # tiny shorthand: add("...") appends one line

    meta = report.get("analysis_metadata", {})
    overview = report.get("project_overview") or {}
    verification = report.get("verification") or {}
    complexity = report.get("complexity_summary", {})
    files = report.get("files", [])

    # ---- Title and header info -------------------------------------------
    add("# Codebase Analysis Report")
    add("")
    add(f"**Repository analyzed:** {meta.get('repository', 'n/a')}  ")
    add(f"**Analyzed at:** {meta.get('analyzed_at', 'n/a')}  ")
    models = meta.get("llm_models") or {}
    if models:
        add(f"**Models:** {models.get('smart')} (logic) / {models.get('fast')} (boilerplate)  ")
    add("")
    add("> This report is generated automatically from `analysis_output.json` - "
        "same information, formatted for humans.")
    add("")

    # ---- Project overview -------------------------------------------------
    if overview:
        add("## What is this project?")
        add("")
        add(overview.get("purpose", ""))
        add("")
        add("## Architecture")
        add("")
        add(overview.get("architecture", ""))
        add("")
        if overview.get("tech_stack"):
            add("**Tech stack:** " + ", ".join(overview["tech_stack"]))
            add("")
        if overview.get("main_features"):
            add("## Main features")
            add("")
            for feature in overview["main_features"]:
                add(f"- {feature}")
            add("")
        if overview.get("noteworthy_aspects"):
            add("## Noteworthy aspects")
            add("")
            for aspect in overview["noteworthy_aspects"]:
                add(f"- {aspect}")
            add("")

    # ---- Numbers at a glance ----------------------------------------------
    add("## Numbers at a glance")
    add("")
    add("| Metric | Value |")
    add("|---|---|")
    add(f"| Files analyzed | {complexity.get('total_files', 'n/a')} |")
    add(f"| Total lines of code | {complexity.get('total_lines_of_code', 'n/a'):,} |"
        if isinstance(complexity.get('total_lines_of_code'), int)
        else f"| Total lines of code | n/a |")
    add(f"| Methods extracted | {verification.get('methods_extracted', 'n/a')} |")
    rate = verification.get("verification_rate_percent")
    add(f"| Extraction verified against source | {rate}% |" if rate is not None
        else "| Extraction verified against source | n/a |")
    add("")

    # ---- Per-layer file sections ------------------------------------------
    add("---")
    add("")
    add("## File-by-file analysis")
    add("")

    # Group the file entries by their architectural layer so the report
    # reads like a guided tour: all controllers together, then services...
    by_layer: dict[str, list[dict]] = {}
    for entry in files:
        by_layer.setdefault(entry.get("layer", "other"), []).append(entry)

    for layer in sorted(by_layer):
        entries = by_layer[layer]
        add(f"### {layer.capitalize()} ({len(entries)} files)")
        add("")
        for entry in entries:
            # Short name for the heading; full path in small text below.
            short_name = entry["file_path"].rsplit("/", 1)[-1]
            add(f"#### {short_name}")
            add("")
            add(f"`{entry['file_path']}`")
            add("")
            add(entry.get("summary", ""))
            add("")

            # A compact facts line: complexity + confidence, if available.
            facts = []
            metrics = entry.get("metrics")
            if metrics:
                facts.append(f"complexity: {metrics.get('complexity_rating')}")
                facts.append(f"{metrics.get('lines_of_code')} lines")
            confidence = entry.get("extraction_confidence")
            if confidence and confidence.get("score_percent") is not None:
                facts.append(f"confidence: {confidence['score_percent']}%")
            if facts:
                add("*" + " | ".join(facts) + "*")
                add("")

            # Key methods as a table - the most scannable format.
            methods = entry.get("key_methods") or []
            if methods:
                add("| Method | What it does |")
                add("|---|---|")
                for m in methods:
                    # Pipe characters inside text would break the table.
                    desc = (m.get("description") or "").replace("|", "/")
                    add(f"| `{m.get('name')}` | {desc} |")
                add("")

    return "\n".join(lines)


def write_report(report: dict, output_path: str) -> None:
    """Render the Markdown and save it next to the JSON output."""
    from pathlib import Path

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_markdown(report), encoding="utf-8")
    logger.info("Human-readable report written to %s", path)
