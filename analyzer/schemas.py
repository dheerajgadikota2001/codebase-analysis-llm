"""
Data models (schemas) for everything the analyzer produces.

These Pydantic models serve two purposes at once:

1. They are handed to the LLM as the *required response format*, so Claude
   is forced to reply with JSON in exactly this shape (no free-form text).
2. They validate the LLM's answer on the way back in - if a response is
   missing a field or has the wrong type, validation fails loudly and we
   retry, instead of silently writing broken data to the output file.

In short: the schema is the contract between our code and the LLM.
"""

from typing import Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# What the LLM returns for each analyzed file
# ---------------------------------------------------------------------------

class MethodInfo(BaseModel):
    """One noteworthy method inside a Java class."""

    name: str = Field(description="The method's name, e.g. 'getCustomerList'.")
    signature: str = Field(
        description=(
            "The full method signature including return type and parameters, "
            "e.g. 'public ResponseEntity<CustomerDto> getCustomer(Long id)'."
        )
    )
    description: str = Field(
        description="One or two plain-English sentences explaining what the method does."
    )


class FileAnalysis(BaseModel):
    """The LLM's understanding of a single source file."""

    file_path: str = Field(
        description="Path of the file relative to the repository root. Copy it exactly from the file header."
    )
    layer: str = Field(
        description=(
            "Architectural layer of the file: one of 'controller', 'service', "
            "'repository', 'entity', 'dto', 'mapper', 'assembler', 'config', "
            "'security', 'exception', 'util', or 'other'."
        )
    )
    summary: str = Field(
        description="Two or three sentences describing the file's purpose and responsibility."
    )
    key_methods: list[MethodInfo] = Field(
        default_factory=list,
        description=(
            "The most important methods in the file (up to 8). Skip trivial "
            "generated boilerplate like plain getters/setters."
        ),
    )
    noteworthy: list[str] = Field(
        default_factory=list,
        description=(
            "Anything a reviewer should know: design patterns used, framework "
            "features, potential issues, or interesting implementation details."
        ),
    )


class BatchAnalysis(BaseModel):
    """The LLM's answer for one batch (a group of files analyzed together)."""

    files: list[FileAnalysis] = Field(
        description="One analysis entry for every file that was provided in the request."
    )


# ---------------------------------------------------------------------------
# What the LLM returns for the whole-project overview
# ---------------------------------------------------------------------------

class ProjectOverview(BaseModel):
    """High-level knowledge about the project as a whole."""

    purpose: str = Field(
        description="A paragraph explaining what this project is and what problem it solves."
    )
    architecture: str = Field(
        description=(
            "A paragraph describing the architectural style and how the layers "
            "(controllers, services, repositories, entities) work together."
        )
    )
    tech_stack: list[str] = Field(
        description="Frameworks, libraries and tools the project relies on."
    )
    main_features: list[str] = Field(
        description="The main functional capabilities exposed by the application."
    )
    noteworthy_aspects: list[str] = Field(
        description=(
            "Observations worth calling out: design patterns, code quality, "
            "complexity hot spots, security setup, and anything unusual."
        )
    )


# ---------------------------------------------------------------------------
# Deterministic metrics we compute ourselves (no LLM involved)
# ---------------------------------------------------------------------------
# These are calculated with plain Python because counting things is a job for
# code, not for a language model. The LLM is only asked for judgement calls.

class FileMetrics(BaseModel):
    """Simple, reproducible complexity numbers for one source file."""

    lines_of_code: int = Field(description="Total number of lines in the file.")
    method_count: int = Field(description="Approximate number of method declarations.")
    max_nesting_depth: int = Field(description="Deepest level of brace nesting - a rough complexity signal.")
    decision_points: int = Field(
        description=(
            "Count of branching keywords (if / for / while / case / catch / "
            "ternary). More decision points = higher cyclomatic complexity."
        )
    )
    complexity_rating: str = Field(
        description="A simple bucket derived from the numbers above: 'low', 'moderate', or 'high'."
    )


# ---------------------------------------------------------------------------
# Internal record used while the pipeline is running
# ---------------------------------------------------------------------------

class SourceFile(BaseModel):
    """Everything we know about one file before the LLM sees it."""

    path: str                      # relative path inside the repo
    layer: str                     # layer guessed from the folder structure
    content: str                   # raw source code
    estimated_tokens: int          # rough token count used for batching
    metrics: Optional[FileMetrics] = None  # filled in by the metrics step
