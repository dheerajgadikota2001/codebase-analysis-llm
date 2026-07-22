"""
ask.py - ask questions about the analyzed codebase, in plain English.

This is a small demonstration of what the pipeline's output enables: once
the codebase has been distilled into structured knowledge (by main.py),
answering questions about it no longer requires reading 10,000 lines of
Java - the LLM can answer from the extracted summaries alone.

Usage (run main.py first so output/analysis_output.json exists):

    python ask.py "Which files handle payments?"
    python ask.py "How does authentication work in this project?"
    python ask.py "Which are the most complex files and why?"

How it works, in three steps:
  1. Load the knowledge file the pipeline produced (analysis_output.json).
  2. Put the project overview + every file's one-line summary into the
     LLM's context, followed by your question.
  3. Print the model's answer, which is grounded in that extracted
     knowledge - the model is explicitly told to answer ONLY from it.

This is the simplest form of retrieval-augmented answering: the whole
knowledge base fits in the context window, so no vector database is needed.
For a much larger codebase, the natural evolution is to embed the summaries
and retrieve only the relevant ones per question (see README extensions).
"""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # pick up the API key from .env, same as main.py

from analyzer import config                      # noqa: E402
from analyzer.llm_analyzer import _build_llm     # noqa: E402

KNOWLEDGE_FILE = Path("output/analysis_output.json")


def build_context(report: dict) -> str:
    """Assemble the knowledge the model may answer from.

    We use the *extracted summaries*, not the raw source code - that is
    the entire point of the pipeline: 10,000 lines of Java became a few
    thousand tokens of distilled knowledge that fits in one request.
    """
    parts: list[str] = []

    overview = report.get("project_overview") or {}
    if overview:
        parts.append("PROJECT OVERVIEW:\n" + json.dumps(overview, indent=2))

    parts.append("PER-FILE KNOWLEDGE (path | layer | summary | key methods):")
    for entry in report.get("files", []):
        methods = ", ".join(m["name"] for m in entry.get("key_methods", []))
        parts.append(
            f"- {entry['file_path']} | {entry['layer']} | "
            f"{entry.get('summary', '')} | methods: {methods or 'n/a'}"
        )
    return "\n".join(parts)


def main() -> int:
    # The question comes from the command line, e.g. python ask.py "..."
    if len(sys.argv) < 2:
        print('Usage: python ask.py "your question about the codebase"')
        return 1
    question = " ".join(sys.argv[1:])

    if not KNOWLEDGE_FILE.exists():
        print("Knowledge file not found - run `python main.py` first to "
              "analyze the codebase.")
        return 1

    report = json.loads(KNOWLEDGE_FILE.read_text(encoding="utf-8"))
    context = build_context(report)

    # One LLM call: the extracted knowledge plus the user's question.
    # The system message pins the model to the knowledge we provide, so
    # answers stay grounded instead of drifting into general knowledge.
    llm = _build_llm(config.SMART_MODEL)
    response = llm.invoke([
        ("system",
         "You are answering questions about a specific codebase. Answer "
         "ONLY from the extracted knowledge provided below. If the answer "
         "is not in the knowledge, say so plainly. Cite file paths when "
         "relevant.\n"
         "FORMAT: your answer is printed in a plain terminal, so do NOT "
         "use Markdown symbols (no #, no **, no backticks). Write short "
         "clear paragraphs and simple dash lists. Keep file names short "
         "(just the class name) unless the full path is essential. Prefer "
         "a concise, well-organized answer over an exhaustive one.\n\n"
         + context),
        # The format reminder sits at the END of the input, right next to
        # the question - long-context models follow instructions near the
        # end far more reliably than ones buried at the top.
        ("human",
         question + "\n\n"
         "(Answer in PLAIN TEXT only - this prints in a terminal. "
         "No #, no **, no backticks, no Markdown of any kind. "
         "Short paragraphs and simple dash lists.)"),
    ])

    print("\n" + str(response.content) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
