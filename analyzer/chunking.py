"""
Token-budget-aware batching (and chunk-splitting for oversized files).

Why this module exists:
The whole repository is ~190 files. Sending them to the LLM one-by-one would
mean ~190 API calls (slow and wasteful), while sending everything at once
would blow past sensible request sizes and degrade answer quality. The middle
path: pack files into batches, where each batch stays under a token budget
and (where possible) contains files from the same architectural layer - so
every request the LLM sees is small, focused, and thematically consistent.

If a single file were ever bigger than the per-request limit, we fall back to
LangChain's Java-aware text splitter, which cuts code on class/method
boundaries instead of mid-statement. (The target repo's largest file is ~380
lines, so in practice this is a safety net rather than the main path - but a
robust pipeline handles the case anyway.)
"""

from langchain_text_splitters import Language, RecursiveCharacterTextSplitter

from . import config
from .log import get_logger
from .schemas import SourceFile

logger = get_logger(__name__)

# A Java-aware splitter: it prefers to cut at class and method boundaries,
# falling back to blank lines and then plain characters only when needed.
# This keeps each chunk semantically meaningful for the LLM.
_java_splitter = RecursiveCharacterTextSplitter.from_language(
    language=Language.JAVA,
    chunk_size=config.SINGLE_FILE_TOKEN_LIMIT * config.CHARS_PER_TOKEN_ESTIMATE,
    chunk_overlap=200,  # small overlap so context isn't lost at cut points
)


def split_oversized_file(source: SourceFile) -> list[SourceFile]:
    """Split one too-big file into several class/method-aligned chunks.

    Each chunk becomes its own pseudo-file (path suffixed with '#chunk-N')
    so the rest of the pipeline can treat it like any other unit of work.
    """
    chunks = _java_splitter.split_text(source.content)
    result = []
    for i, chunk in enumerate(chunks, start=1):
        result.append(
            SourceFile(
                path=f"{source.path}#chunk-{i}",
                layer=source.layer,
                content=chunk,
                estimated_tokens=len(chunk) // config.CHARS_PER_TOKEN_ESTIMATE,
                metrics=source.metrics,  # metrics describe the whole file
            )
        )
    logger.info("Split oversized file %s into %d chunks", source.path, len(result))
    return result


def build_batches(files: list[SourceFile]) -> list[list[SourceFile]]:
    """Group files into token-budgeted batches, keeping layers together.

    Strategy:
      1. Group files by layer (all controllers together, all DTOs together...)
         so each LLM request has a consistent theme - this measurably improves
         the quality and consistency of the extracted descriptions.
      2. Inside each layer, greedily fill batches until the token budget is
         reached, then start a new batch.
      3. Any file too large to share a batch is split first (see above).
    """
    # --- Step 1: bucket the files by architectural layer -------------------
    by_layer: dict[str, list[SourceFile]] = {}
    for f in files:
        by_layer.setdefault(f.layer, []).append(f)

    batches: list[list[SourceFile]] = []

    # --- Step 2: greedy packing inside each layer --------------------------
    for layer in sorted(by_layer):
        current: list[SourceFile] = []
        current_tokens = 0

        for f in by_layer[layer]:
            # Safety net: a file bigger than the per-request limit gets split
            # into its own dedicated chunk-batches.
            if f.estimated_tokens > config.SINGLE_FILE_TOKEN_LIMIT:
                for chunk in split_oversized_file(f):
                    batches.append([chunk])
                continue

            # Close the current batch and start a fresh one if adding this
            # file would either overflow the input-token budget OR exceed
            # the per-batch file cap (which protects the *output* side -
            # see MAX_FILES_PER_BATCH in config.py).
            if current and (
                current_tokens + f.estimated_tokens > config.BATCH_TOKEN_BUDGET
                or len(current) >= config.MAX_FILES_PER_BATCH
            ):
                batches.append(current)
                current = []
                current_tokens = 0

            current.append(f)
            current_tokens += f.estimated_tokens

        if current:  # don't forget the last partially-filled batch
            batches.append(current)

    total_files = sum(len(b) for b in batches)
    logger.info("Packed %d files into %d batches (budget: %s tokens per request)",
                total_files, len(batches), f"{config.BATCH_TOKEN_BUDGET:,}")
    return batches
