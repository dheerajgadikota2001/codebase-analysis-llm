"""
Tests for layer classification, token estimation, batching, and tree map.

All offline - no repository clone, no API key needed.
"""

from analyzer import config
from analyzer.chunking import build_batches
from analyzer.repo_loader import build_tree_map, estimate_tokens, guess_layer
from analyzer.schemas import SourceFile


def make_file(path: str, layer: str, size_tokens: int) -> SourceFile:
    """Helper: fabricate a file record of a given estimated size."""
    return SourceFile(path=path, layer=layer,
                      content="x" * (size_tokens * config.CHARS_PER_TOKEN_ESTIMATE),
                      estimated_tokens=size_tokens)


# ---------------------------------------------------------------------------
# Layer classification
# ---------------------------------------------------------------------------

def test_controller_layer_detected_from_path():
    path = "src/main/java/com/example/app/services/customer/controller/CustomerController.java"
    assert guess_layer(path) == "controller"


def test_dto_layer_detected_from_path():
    path = "src/main/java/com/example/app/services/rental/domain/dto/RentalDto.java"
    assert guess_layer(path) == "dto"


def test_unknown_path_falls_back_to_other():
    assert guess_layer("src/main/java/com/example/app/Application.java") == "other"


# ---------------------------------------------------------------------------
# Token estimation
# ---------------------------------------------------------------------------

def test_token_estimate_uses_chars_per_token_rule():
    text = "a" * 400
    assert estimate_tokens(text) == 400 // config.CHARS_PER_TOKEN_ESTIMATE


# ---------------------------------------------------------------------------
# Batching
# ---------------------------------------------------------------------------

def test_batches_respect_token_budget():
    # 10 files of 5k tokens with a 12k budget -> max 2 per batch.
    files = [make_file(f"a/service/F{i}.java", "service", 5_000) for i in range(10)]
    batches = build_batches(files)
    for batch in batches:
        assert sum(f.estimated_tokens for f in batch) <= config.BATCH_TOKEN_BUDGET


def test_file_count_cap_protects_output_tokens():
    # 50 tiny files fit the input budget easily, but describing them all in
    # one response would overflow the OUTPUT token limit - the cap splits them.
    files = [make_file(f"a/repository/R{i}.java", "repository", 50) for i in range(50)]
    batches = build_batches(files)
    for batch in batches:
        assert len(batch) <= config.MAX_FILES_PER_BATCH


def test_batches_do_not_mix_layers():
    files = [
        make_file("a/controller/A.java", "controller", 100),
        make_file("a/service/B.java", "service", 100),
    ]
    for batch in build_batches(files):
        layers = {f.layer for f in batch}
        assert len(layers) == 1  # each batch is single-layer by design


def test_oversized_file_gets_split_not_dropped():
    big = make_file("a/service/Huge.java", "service",
                    config.SINGLE_FILE_TOKEN_LIMIT + 1_000)
    batches = build_batches([big])
    # The file must still be represented - as one or more chunk entries.
    all_paths = [f.path for batch in batches for f in batch]
    assert all_paths, "oversized file disappeared from batching"
    assert all("Huge.java" in p for p in all_paths)


# ---------------------------------------------------------------------------
# Tree map
# ---------------------------------------------------------------------------

def test_tree_map_groups_files_by_folder():
    files = [
        make_file("src/main/java/com/example/app/services/customer/controller/CustomerController.java",
                  "controller", 10),
        make_file("src/main/java/com/example/app/services/customer/service/CustomerService.java",
                  "service", 10),
    ]
    tree = build_tree_map(files)
    # Both files should appear, grouped under short folder names.
    assert "CustomerController.java" in tree
    assert "CustomerService.java" in tree
    assert "services/customer/controller" in tree
