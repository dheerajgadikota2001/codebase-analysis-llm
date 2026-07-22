"""
Tests for the Markdown report generator.

Offline like everything else: feed a small fake report dictionary in,
check the rendered Markdown contains what a human reader needs.
"""

from analyzer.report import render_markdown

FAKE_REPORT = {
    "analysis_metadata": {
        "repository": "https://github.com/example/repo.git",
        "analyzed_at": "2026-07-21T12:00:00+00:00",
        "llm_models": {"smart": "model-a", "fast": "model-b"},
    },
    "project_overview": {
        "purpose": "A demo project for testing.",
        "architecture": "Classic layered architecture.",
        "tech_stack": ["Spring Boot", "JPA"],
        "main_features": ["CRUD for customers"],
        "noteworthy_aspects": ["Uses Lombok heavily"],
    },
    "verification": {"methods_extracted": 2, "verification_rate_percent": 100.0},
    "complexity_summary": {"total_files": 1, "total_lines_of_code": 100},
    "files": [
        {
            "file_path": "src/a/controller/DemoController.java",
            "layer": "controller",
            "summary": "Handles demo requests.",
            "key_methods": [
                {"name": "getDemo", "signature": "s", "description": "Returns a demo."},
            ],
            "noteworthy": [],
            "metrics": {"lines_of_code": 100, "method_count": 1,
                        "max_nesting_depth": 2, "decision_points": 1,
                        "complexity_rating": "low"},
            "extraction_confidence": {"score_percent": 100.0, "basis": "1 of 1"},
        },
    ],
}


def test_report_contains_overview_and_stats():
    md = render_markdown(FAKE_REPORT)
    assert "# Codebase Analysis Report" in md
    assert "A demo project for testing." in md          # purpose text
    assert "Spring Boot" in md                          # tech stack
    assert "| Files analyzed | 1 |" in md               # stats table


def test_report_groups_files_by_layer_with_methods():
    md = render_markdown(FAKE_REPORT)
    assert "### Controller (1 files)" in md             # layer section
    assert "#### DemoController.java" in md             # file heading
    assert "`getDemo`" in md                            # method table row
    assert "confidence: 100.0%" in md                   # confidence badge


def test_report_survives_missing_optional_sections():
    # A dry-run report has no overview/verification - must not crash.
    bare = {
        "analysis_metadata": {"repository": "r", "analyzed_at": "t"},
        "project_overview": None,
        "verification": None,
        "complexity_summary": {"total_files": 0, "total_lines_of_code": 0},
        "files": [],
    }
    md = render_markdown(bare)
    assert "# Codebase Analysis Report" in md
