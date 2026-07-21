"""
Central configuration for the codebase analyzer.

Everything tunable lives here in one place, so if we ever want to point the
analyzer at a different repository, use a different Claude model, or change
how much code we pack into a single LLM request, we only edit this file.
"""

import os

# ---------------------------------------------------------------------------
# Repository settings
# ---------------------------------------------------------------------------

# The GitHub project we are asked to analyze (from the assignment PDF).
DEFAULT_REPO_URL = "https://github.com/codejsha/spring-rest-sakila.git"

# Where the repository gets cloned on the local machine before analysis.
DEFAULT_CLONE_DIR = "workdir/spring-rest-sakila"

# We only analyze the application's main source code. Test code, build
# scripts, and generated files are deliberately skipped to keep the analysis
# focused and the API cost low. This is a conscious scope decision and is
# documented in the README.
SOURCE_ROOT = "src/main/java"

# Only files with these extensions are read. For this assignment the target
# repo is 99.8% Java, so a single extension is enough.
INCLUDE_EXTENSIONS = {".java"}

# ---------------------------------------------------------------------------
# LLM settings
# ---------------------------------------------------------------------------

# PROVIDER SWITCH: the pipeline can run on any of three LLM providers.
# Set LLM_PROVIDER in the .env file - no code changes needed:
#
#   "anthropic" - Claude models via the Anthropic API (paid, best quality)
#   "gemini"    - Google Gemini via AI Studio (generous free tier)
#   "openai"    - any OpenAI-compatible endpoint, e.g. NVIDIA NIM's free
#                 hosted models (Llama, Qwen, DeepSeek...) or Groq
#
# Each provider needs its own API key (see .env.example).
PROVIDER = os.getenv("LLM_PROVIDER", "anthropic").lower()

# Base URL used only by the "openai" provider. Default points at NVIDIA NIM.
OPENAI_COMPAT_BASE_URL = os.getenv(
    "OPENAI_COMPAT_BASE_URL", "https://integrate.api.nvidia.com/v1"
)

# Sensible default models per provider. SMART handles business logic,
# FAST handles boilerplate (see model routing below). Free providers use
# the same model for both - routing still works, it just routes to one place.
_DEFAULT_MODELS = {
    "anthropic": {"smart": "claude-sonnet-4-5", "fast": "claude-haiku-4-5"},
    "gemini": {"smart": "gemini-2.5-flash", "fast": "gemini-2.5-flash"},
    "openai": {"smart": "meta/llama-3.3-70b-instruct",
               "fast": "meta/llama-3.3-70b-instruct"},
}

# MODEL ROUTING: we use two models and pick per batch, based on what kind
# of code is being analyzed. The idea: don't pay premium-model prices to
# describe boilerplate.
#
#   - SMART_MODEL handles code with real business logic (controllers,
#     services, security...) where deep comprehension matters.
#   - FAST_MODEL handles repetitive, pattern-heavy code (DTOs, entities,
#     mappers...) that a cheaper model describes just as well.
#
# Both can be overridden via environment variables without touching code.
SMART_MODEL = os.getenv("ANTHROPIC_MODEL", _DEFAULT_MODELS[PROVIDER]["smart"])
FAST_MODEL = os.getenv("ANTHROPIC_FAST_MODEL", _DEFAULT_MODELS[PROVIDER]["fast"])

# Layers routed to the FAST model. These are data-shaped, low-logic layers:
# mostly field declarations, generated mappings, and constants. Everything
# not listed here goes to the SMART model.
FAST_MODEL_LAYERS = {
    "dto", "entity", "mapper", "assembler", "converter",
    "serializer", "constant", "value_object",
}

# Kept for backward compatibility anywhere a single default is needed.
MODEL_NAME = SMART_MODEL


def model_for_layer(layer: str) -> str:
    """Decide which model analyzes a given architectural layer."""
    return FAST_MODEL if layer in FAST_MODEL_LAYERS else SMART_MODEL


# Published per-million-token prices, used to report an estimated cost in
# the run summary. If Anthropic changes pricing, update the numbers here -
# they only affect the *reported estimate*, never the actual billing.
PRICING_PER_MTOK = {
    "claude-sonnet-4-5": {"input": 3.00, "output": 15.00},
    "claude-haiku-4-5": {"input": 1.00, "output": 5.00},
}

# Which environment variable must hold the API key, per provider.
# Used for the fail-early check before any calls are made.
API_KEY_ENV_VARS = {
    "anthropic": "ANTHROPIC_API_KEY",
    "gemini": "GOOGLE_API_KEY",
    "openai": "OPENAI_COMPAT_API_KEY",
}
API_KEY_ENV_VAR = API_KEY_ENV_VARS.get(PROVIDER, "ANTHROPIC_API_KEY")

# Maximum tokens the model may generate in a single response. Analysis of a
# batch of files produces a fair amount of JSON, so we give it headroom.
MAX_OUTPUT_TOKENS = 8192

# Temperature 0 = deterministic, repeatable answers. For structured data
# extraction we want consistency, not creativity.
TEMPERATURE = 0.0

# How many LLM requests may run in parallel. Higher = faster overall run,
# but more likely to bump into API rate limits. Free tiers have tight
# requests-per-minute limits (e.g. Gemini free: 10/min), so they get a
# lower default. Override with the MAX_CONCURRENCY environment variable.
_DEFAULT_CONCURRENCY = {"anthropic": 4, "gemini": 2, "openai": 2}
MAX_CONCURRENCY = int(
    os.getenv("MAX_CONCURRENCY", _DEFAULT_CONCURRENCY.get(PROVIDER, 2))
)

# How many times to retry an LLM call whose response failed validation
# (e.g. malformed JSON) before giving up on that batch.
MAX_RETRIES = 2

# Give up on any single request after this many seconds. Free-tier endpoints
# can be slow, so this is generous - but a silently hung connection should
# fail loudly and get recorded, not stall the whole run forever.
REQUEST_TIMEOUT_SECONDS = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "240"))

# ---------------------------------------------------------------------------
# Token budgeting
# ---------------------------------------------------------------------------

# Rough rule of thumb: 1 token is about 4 characters of source code. We use
# this estimate to pack files into batches without calling a tokenizer for
# every file. A 25% safety margin is built into the batch budget below.
CHARS_PER_TOKEN_ESTIMATE = 4

# Cap on how many FILES may share one batch, independent of token size.
# Why: 50 tiny files can fit under the input-token budget, but describing
# 50 files needs more OUTPUT tokens than one response allows - the reply
# gets cut off mid-JSON and fails validation. Capping the file count keeps
# every response comfortably inside the output limit.
MAX_FILES_PER_BATCH = 12

# The maximum estimated tokens of *source code* we pack into one LLM request.
# Claude's context window is far larger (200k tokens), but smaller, focused
# requests produce more accurate per-file analysis and keep each response
# comfortably inside MAX_OUTPUT_TOKENS.
BATCH_TOKEN_BUDGET = 12_000

# If one single file is bigger than this, it cannot share a batch with other
# files and gets split into class/method-sized chunks instead (rare - the
# largest file in the target repo is ~380 lines, well under this limit).
SINGLE_FILE_TOKEN_LIMIT = 10_000

# ---------------------------------------------------------------------------
# Output settings
# ---------------------------------------------------------------------------

# Name of the final structured knowledge file the assignment asks for.
DEFAULT_OUTPUT_FILE = "output/analysis_output.json"

# ---------------------------------------------------------------------------
# Caching
# ---------------------------------------------------------------------------

# Folder where per-file analyses are stored, keyed by a fingerprint (hash)
# of each file's content. Unchanged files are served from here on re-runs,
# so only new or modified code ever costs an API call. Delete this folder
# (or run with --no-cache) to force a full fresh analysis.
CACHE_DIR = "cache"
