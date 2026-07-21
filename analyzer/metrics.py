"""
Deterministic code-complexity metrics - computed with plain Python.

Design principle: never ask an LLM to count things. Counting lines, methods
and branching keywords is a mechanical job that regular code does perfectly
and reproducibly every time. The LLM is reserved for judgement calls (what
does this code *mean*), and it receives these numbers as extra context so
its commentary is grounded in real measurements.
"""

import re

from .log import get_logger
from .schemas import FileMetrics, SourceFile

logger = get_logger(__name__)

# Regex that spots Java method declarations, e.g.:
#   public ResponseEntity<CustomerDto> getCustomer(Long id) {
# It looks for: optional visibility keyword + more words (return type etc.)
# + a name + an opening parenthesis... ending with '{' on the same line.
METHOD_PATTERN = re.compile(
    r"^\s*(?:public|protected|private|static|final|synchronized|abstract|default|\s)+"
    r"[\w<>\[\],\s\.\?]+\s+\w+\s*\([^;]*\)\s*(?:throws [\w,\s\.]+)?\s*\{",
    re.MULTILINE,
)

# Branching keywords. Each one adds a possible extra path through the code,
# which is the core idea behind cyclomatic complexity.
DECISION_PATTERN = re.compile(
    r"\b(if|for|while|case|catch)\b|\?\s*[^:]+:"
)


def measure_file(source: SourceFile) -> FileMetrics:
    """Compute the complexity numbers for a single source file."""
    code = source.content

    # 1. Lines of code - the simplest size measure there is.
    lines_of_code = len(code.splitlines())

    # 2. Method count - how many method declarations the regex can find.
    method_count = len(METHOD_PATTERN.findall(code))

    # 3. Max nesting depth - walk the file character by character and track
    #    how deeply the curly braces nest. Deep nesting usually means code
    #    that is hard to read and test.
    depth = 0
    max_depth = 0
    for char in code:
        if char == "{":
            depth += 1
            max_depth = max(max_depth, depth)
        elif char == "}":
            depth = max(0, depth - 1)

    # 4. Decision points - every if/for/while/case/catch/ternary is a fork
    #    in the road. More forks = more paths = higher complexity.
    decision_points = len(DECISION_PATTERN.findall(code))

    # 5. Convert the raw numbers into a human-friendly bucket. Thresholds
    #    are intentionally simple - the goal is a quick signal, not a
    #    scientific score.
    if decision_points > 25 or max_depth > 6:
        rating = "high"
    elif decision_points > 10 or max_depth > 4:
        rating = "moderate"
    else:
        rating = "low"

    return FileMetrics(
        lines_of_code=lines_of_code,
        method_count=method_count,
        max_nesting_depth=max_depth,
        decision_points=decision_points,
        complexity_rating=rating,
    )


def measure_all(files: list[SourceFile]) -> None:
    """Attach metrics to every loaded file (modifies the records in place)."""
    for f in files:
        f.metrics = measure_file(f)
    logger.info("Computed complexity metrics for %d files", len(files))
