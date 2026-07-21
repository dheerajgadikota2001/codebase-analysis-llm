"""
Logging setup - one place that configures how the pipeline reports progress.

Why a logging library instead of print()?
  - Every line gets a timestamp and a severity level (INFO, WARNING, ERROR),
    so when something goes wrong you can see exactly when and how serious.
  - Verbosity can be changed in one place (e.g. quiet mode for automation,
    debug mode for troubleshooting) without touching the rest of the code.
  - Output can later be redirected to a file or a monitoring system with a
    couple of lines here - print() can't do any of that.

Every module in this project gets its logger the same way:

    from .log import get_logger
    logger = get_logger(__name__)
"""

import logging
import sys


def configure(level: int = logging.INFO) -> None:
    """Set up the log format for the whole program. Called once, in main.py.

    Example output line:
        14:32:07 INFO  [analyzer.cache] 188 files loaded from cache
    """
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s %(levelname)-7s [%(name)s] %(message)s",
            datefmt="%H:%M:%S",
        )
    )
    root = logging.getLogger("analyzer")
    root.setLevel(level)
    root.handlers.clear()   # avoid duplicate lines if configure() runs twice
    root.addHandler(handler)
    root.propagate = False


def get_logger(module_name: str) -> logging.Logger:
    """Give each module its own named logger under the 'analyzer' family."""
    # __name__ arrives like 'analyzer.cache'; keep it - the name shows up
    # in every log line, telling the reader which stage is talking.
    return logging.getLogger(module_name)
