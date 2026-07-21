"""
Tests for the content-hash cache and the self-verification harness.

All offline - the 'LLM output' is faked, which is exactly the point:
we can prove the cache and the fact-checker work without one API call.
"""

from analyzer import cache, config
from analyzer.schemas import FileAnalysis, MethodInfo, SourceFile
from analyzer.verify import verify_analyses

JAVA_SOURCE = """\
public class CustomerService {
    public Customer getCustomer(Long id) {
        return repository.findById(id);
    }
}
"""


def make_file() -> SourceFile:
    return SourceFile(path="a/service/CustomerService.java", layer="service",
                      content=JAVA_SOURCE, estimated_tokens=50)


def fake_analysis(methods: list[MethodInfo]) -> FileAnalysis:
    """Pretend the LLM analyzed the file and reported these methods."""
    return FileAnalysis(file_path="a/service/CustomerService.java",
                        layer="service", summary="test summary",
                        key_methods=methods)


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

def test_real_method_is_verified():
    analysis = fake_analysis(
        [MethodInfo(name="getCustomer", signature="s", description="d")]
    )
    result = verify_analyses([analysis], [make_file()])
    assert result["methods_verified"] == 1
    assert result["verification_rate_percent"] == 100.0


def test_hallucinated_method_is_caught():
    analysis = fake_analysis(
        [MethodInfo(name="launchRocket", signature="s", description="d")]
    )
    result = verify_analyses([analysis], [make_file()])
    assert result["methods_verified"] == 0
    assert result["unverified_methods"][0]["method"] == "launchRocket"


def test_unknown_file_path_is_flagged():
    bad = FileAnalysis(file_path="does/not/Exist.java", layer="other",
                       summary="s", key_methods=[])
    result = verify_analyses([bad], [make_file()])
    assert "does/not/Exist.java" in result["unknown_file_paths_reported_by_llm"]


# ---------------------------------------------------------------------------
# Cache
# ---------------------------------------------------------------------------

def test_cache_round_trip(tmp_path, monkeypatch):
    # Point the cache at a temporary folder so tests never touch real state.
    monkeypatch.setattr(config, "CACHE_DIR", str(tmp_path / "cache"))

    source = make_file()
    analysis = fake_analysis(
        [MethodInfo(name="getCustomer", signature="s", description="d")]
    )

    # Save, then reload: the file should now be a cache hit.
    cache.save_to_cache([analysis], [source])
    cached, remaining = cache.load_cached([source])

    assert len(cached) == 1
    assert cached[0].file_path == source.path
    assert remaining == []  # nothing left to analyze


def test_changed_content_invalidates_cache(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", str(tmp_path / "cache"))

    source = make_file()
    cache.save_to_cache(
        [fake_analysis([MethodInfo(name="getCustomer", signature="s", description="d")])],
        [source],
    )

    # Simulate the file being edited: content changes -> fingerprint changes.
    edited = source.model_copy(update={"content": source.content + "// edited\n"})
    cached, remaining = cache.load_cached([edited])

    assert cached == []           # old analysis must NOT be reused
    assert remaining == [edited]  # the edited file needs fresh analysis


def test_chunk_pseudo_files_are_not_cached(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "CACHE_DIR", str(tmp_path / "cache"))

    source = make_file()
    chunk_analysis = FileAnalysis(
        file_path="a/service/CustomerService.java#chunk-1",
        layer="service", summary="partial", key_methods=[],
    )
    cache.save_to_cache([chunk_analysis], [source])

    cached, _ = cache.load_cached([source])
    assert cached == []  # a partial chunk must never masquerade as the whole file
