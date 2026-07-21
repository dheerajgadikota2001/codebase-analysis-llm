"""
Content-hash caching: never pay twice to analyze the same code.

The idea (borrowed from how build tools and data pipelines work):

  - Every file's raw content is fingerprinted with a SHA-256 hash.
    If even one character of the file changes, the fingerprint changes.
  - After the LLM analyzes a file, we save its analysis to a small JSON
    file on disk, named after that fingerprint.
  - On the next run, files whose fingerprint already has a saved analysis
    are simply loaded from disk - no API call, no cost, no waiting.

The practical effect: the first run analyzes everything; a second run of
the same code costs $0 and finishes in seconds; and if only 3 files
changed, only those 3 files are re-analyzed. This is the same
"incremental sync" pattern used by production data-ingestion pipelines.

The model name is mixed into the fingerprint too, because an analysis
produced by a different model is not the same analysis - switching models
correctly invalidates the cache.
"""

import hashlib
import json
from pathlib import Path

from . import config
from .log import get_logger
from .schemas import FileAnalysis, SourceFile

logger = get_logger(__name__)


def _fingerprint(source: SourceFile) -> str:
    """Compute the cache key for one file: SHA-256 of (model + content).

    The model is chosen per layer (see model routing in config.py), so a
    DTO cached under the fast model stays valid until either the file's
    content changes or the routing sends that layer to a different model.
    """
    model = config.model_for_layer(source.layer)
    material = (model + "\n" + source.content).encode("utf-8")
    return hashlib.sha256(material).hexdigest()


def _cache_path(fingerprint: str) -> Path:
    """Where on disk the cached analysis for this fingerprint lives."""
    return Path(config.CACHE_DIR) / f"{fingerprint}.json"


def load_cached(
    files: list[SourceFile],
) -> tuple[list[FileAnalysis], list[SourceFile]]:
    """Split the files into 'already analyzed' and 'still needs the LLM'.

    Returns two lists:
      - cached_analyses: analyses loaded straight from disk (free),
      - remaining_files: files with no cache entry, which the pipeline
        will send to the LLM as usual.
    """
    cached_analyses: list[FileAnalysis] = []
    remaining_files: list[SourceFile] = []

    for f in files:
        path = _cache_path(_fingerprint(f))
        if path.exists():
            # Cache hit: re-create the analysis object from the saved JSON.
            data = json.loads(path.read_text(encoding="utf-8"))
            analysis = FileAnalysis.model_validate(data)
            # Normalize the stored path to forward slashes - entries cached
            # by older runs on Windows may carry backslashes, which would
            # break the joins with metrics and verification.
            analysis.file_path = analysis.file_path.replace("\\", "/")
            cached_analyses.append(analysis)
        else:
            # Cache miss: this file goes to the LLM.
            remaining_files.append(f)

    if cached_analyses:
        logger.info("%d files loaded from cache, %d need fresh analysis",
                    len(cached_analyses), len(remaining_files))
    return cached_analyses, remaining_files


def save_to_cache(analyses: list[FileAnalysis], files: list[SourceFile]) -> None:
    """Store fresh LLM analyses on disk so future runs can reuse them."""
    # Build a quick lookup: file path -> fingerprint.
    fingerprint_by_path = {f.path: _fingerprint(f) for f in files}

    Path(config.CACHE_DIR).mkdir(parents=True, exist_ok=True)
    saved = 0
    for analysis in analyses:
        # Chunk pseudo-files (path ending '#chunk-N') describe a piece of a
        # file, not the whole file, so caching them would be misleading.
        # They are rare (only oversized files) - we simply skip them.
        if "#chunk-" in analysis.file_path:
            continue

        fingerprint = fingerprint_by_path.get(analysis.file_path)
        if fingerprint is None:
            continue  # LLM returned a path we don't recognize - don't cache it

        _cache_path(fingerprint).write_text(
            json.dumps(analysis.model_dump(), indent=2), encoding="utf-8"
        )
        saved += 1

    if saved:
        logger.info("Saved %d fresh analyses to %s/", saved, config.CACHE_DIR)
