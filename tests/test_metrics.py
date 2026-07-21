"""
Tests for the deterministic complexity metrics.

These run entirely offline - no repository, no API key, no cost. That is
the whole point: the parts of the pipeline that don't need an LLM can be
proven correct without ever burning a token.

Run all tests with:  pytest
"""

from analyzer.metrics import measure_file
from analyzer.schemas import SourceFile


def make_file(code: str) -> SourceFile:
    """Small helper: wrap a code snippet in a SourceFile record."""
    return SourceFile(path="Test.java", layer="other", content=code,
                      estimated_tokens=len(code) // 4)


# A tiny hand-written Java class where we KNOW the right answers,
# so the test can check the metrics against ground truth.
SIMPLE_CLASS = """\
public class Greeter {
    public String greet(String name) {
        if (name == null) {
            return "Hello, stranger";
        }
        return "Hello, " + name;
    }
}
"""


def test_lines_of_code_counted():
    metrics = measure_file(make_file(SIMPLE_CLASS))
    assert metrics.lines_of_code == 8  # exactly the lines in the snippet


def test_method_detected():
    metrics = measure_file(make_file(SIMPLE_CLASS))
    assert metrics.method_count == 1  # just greet()


def test_decision_points_counted():
    # One 'if' statement = one decision point.
    metrics = measure_file(make_file(SIMPLE_CLASS))
    assert metrics.decision_points == 1


def test_nesting_depth():
    # class { -> depth 1, method { -> depth 2, if { -> depth 3
    metrics = measure_file(make_file(SIMPLE_CLASS))
    assert metrics.max_nesting_depth == 3


def test_simple_code_rated_low():
    metrics = measure_file(make_file(SIMPLE_CLASS))
    assert metrics.complexity_rating == "low"


def test_branch_heavy_code_rated_higher():
    # Generate code with 30 'if' statements - should NOT be rated 'low'.
    branchy = "public class Busy {\n" + \
              "    public void run(int x) {\n" + \
              "        if (x > 0) { x--; }\n" * 30 + \
              "    }\n}\n"
    metrics = measure_file(make_file(branchy))
    assert metrics.complexity_rating in ("moderate", "high")
