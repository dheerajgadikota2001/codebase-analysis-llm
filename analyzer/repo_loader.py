"""
Step 1 of the pipeline: get the code onto disk and into memory.

This module knows how to:
  - clone the GitHub repository (or reuse an existing local copy),
  - walk the source tree and pick out the files we care about,
  - guess each file's architectural layer from its folder path.

No LLM is involved here - this is plain, reliable data ingestion.
"""

import subprocess
from pathlib import Path

from . import config
from .log import get_logger
from .schemas import SourceFile

logger = get_logger(__name__)

# Folder-name hints used to classify a file into an architectural layer.
# The target repo follows a very consistent package convention
# (e.g. .../customer/controller/CustomerController.java), so the parent
# folders tell us exactly what role a file plays. Order matters: the first
# hint found in the path wins.
LAYER_HINTS = [
    ("controller", "controller"),
    ("service", "service"),
    ("repository", "repository"),
    ("entity", "entity"),
    ("dto", "dto"),
    ("mapper", "mapper"),
    ("assembler", "assembler"),
    ("converter", "converter"),
    ("serializer", "serializer"),
    ("config", "config"),
    ("security", "security"),
    ("exception", "exception"),
    ("filter", "filter"),
    ("constant", "constant"),
    ("util", "util"),
    ("vo", "value_object"),
]


def clone_repository(repo_url: str, clone_dir: str) -> Path:
    """Clone the repo if we don't already have it; otherwise reuse it.

    Reusing an existing clone makes repeated runs fast and free, and it means
    the pipeline is resumable - an interrupted run doesn't force a re-download.
    """
    target = Path(clone_dir)

    if (target / ".git").exists():
        # Already cloned on a previous run - nothing to do.
        logger.info("Reusing existing clone at %s", target)
        return target

    logger.info("Cloning %s -> %s", repo_url, target)
    target.parent.mkdir(parents=True, exist_ok=True)

    # '--depth 1' downloads only the latest snapshot, not the full history.
    # We are analyzing code, not commit history, so this is much faster.
    subprocess.run(
        ["git", "clone", "--depth", "1", repo_url, str(target)],
        check=True,
    )
    return target


def guess_layer(relative_path: str) -> str:
    """Work out which architectural layer a file belongs to from its path.

    Example: 'src/main/java/.../customer/controller/CustomerController.java'
    contains the folder 'controller', so the file is classified 'controller'.
    """
    # Split the path into folder names and compare each against our hints.
    parts = relative_path.replace("\\", "/").split("/")
    for hint, layer in LAYER_HINTS:
        if hint in parts:
            return layer
    return "other"


def estimate_tokens(text: str) -> int:
    """Cheap token estimate: ~4 characters of code per token.

    Exact token counts differ slightly by model, so instead of paying for a
    tokenizer pass on every file we use this well-known approximation and
    keep a generous safety margin in the batch budget (see config.py).
    """
    return len(text) // config.CHARS_PER_TOKEN_ESTIMATE


def load_source_files(repo_dir: Path) -> list[SourceFile]:
    """Read every Java file under src/main/java into memory.

    Returns a list of SourceFile records - the raw material for every later
    stage of the pipeline.
    """
    source_root = repo_dir / config.SOURCE_ROOT
    if not source_root.exists():
        raise FileNotFoundError(
            f"Expected source folder not found: {source_root}. "
            "Did the clone succeed?"
        )

    files: list[SourceFile] = []

    # rglob('*') walks the whole tree; we keep only the extensions we want.
    for path in sorted(source_root.rglob("*")):
        if path.suffix not in config.INCLUDE_EXTENSIONS or not path.is_file():
            continue

        content = path.read_text(encoding="utf-8", errors="replace")
        # Always store paths with forward slashes, even on Windows. LLMs
        # normalize paths to forward slashes in their answers, so using one
        # canonical form everywhere keeps cache lookups, verification, and
        # metrics joins working identically on every operating system.
        relative = str(path.relative_to(repo_dir)).replace("\\", "/")

        files.append(
            SourceFile(
                path=relative,
                layer=guess_layer(relative),
                content=content,
                estimated_tokens=estimate_tokens(content),
            )
        )

    logger.info("Loaded %d Java files (~%s estimated tokens)",
                len(files), f"{sum(f.estimated_tokens for f in files):,}")
    return files


def build_tree_map(files: list[SourceFile]) -> str:
    """Build a compact map of the project's folder structure.

    This map is included in every LLM request (it costs only a few hundred
    tokens) so the model always sees the big picture: when it reads
    ActorController.java it already knows ActorService.java exists next
    door, which lets it describe how the pieces connect.

    Format - one line per package, listing the file names inside it:
        services/customer/controller: CustomerController.java
        services/customer/service: CustomerService.java, ...
    """
    # Group file names by their parent folder (with the long common prefix
    # stripped so we don't repeat 'src/main/java/com/example/app' 190 times).
    common_prefix = f"{config.SOURCE_ROOT}/com/example/app/"
    by_package: dict[str, list[str]] = {}
    for f in files:
        normalized = f.path.replace("\\", "/")
        folder, _, filename = normalized.rpartition("/")
        folder = folder.replace(common_prefix, "") or "(root)"
        by_package.setdefault(folder, []).append(filename)

    lines = [
        f"{folder}: {', '.join(sorted(names))}"
        for folder, names in sorted(by_package.items())
    ]
    return "\n".join(lines)
