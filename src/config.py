"""Configuration loading and constants for GatsbyAI."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Project Paths --------------------------------------------------------

PROJECT_ROOT = Path(__file__).parent.parent
PROMPTS_DIR = PROJECT_ROOT / "prompts"
DATA_DIR = PROJECT_ROOT / "data"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"

# --- LLM Provider Configuration -------------------------------------------

# Provider: "openrouter" (default, cheap DeepSeek V3) or "anthropic" (direct, fallback)
DEFAULT_PROVIDER = os.getenv("DEFAULT_PROVIDER", "anthropic")

# OpenRouter models (via OpenAI-compatible API)
DEFAULT_MODEL = "anthropic/claude-haiku-4-5"  # 200k context, good at instruction following, affordable
ESCALATION_MODEL = "anthropic/claude-haiku-4-5"  # same as default for now
VERIFICATION_MODEL = "anthropic/claude-haiku-4-5"

# Anthropic direct models
ANTHROPIC_DEFAULT_MODEL = "claude-haiku-4-5-20251001"
ANTHROPIC_ESCALATION_MODEL = "claude-sonnet-4-20250514"
ANTHROPIC_VERIFICATION_MODEL = "claude-haiku-4-5-20251001"

# --- API Configuration ----------------------------------------------------

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MAX_TOKENS = 4096
RESEARCH_MAX_TOKENS = 16384
TRANSLATION_MAX_TOKENS = 16384
ANTHROPIC_TIMEOUT_SECONDS = 300

# --- Tracing Configuration ------------------------------------------------

# Set OTEL_EXPORTER_OTLP_ENDPOINT for production OTLP export.
# Leave unset for console-only tracing (development default).
OTEL_EXPORTER_OTLP_ENDPOINT = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "")
TRACING_ENABLED = os.getenv("TRACING_ENABLED", "true").lower() == "true"

# --- Pipeline Limits ------------------------------------------------------

MAX_FEEDBACK_LOOPS = 2
MAX_SELF_CRITIQUE_CYCLES = 2

# --- Retry Limits by Agent ------------------------------------------------

MAX_RETRIES: dict[str, int] = {
    "research": 2,
    "planner": 2,
    "section_writer": 3,
    "synthesizer": 2,
    "translator": 3,
}

# --- Eval Thresholds ------------------------------------------------------

BACK_TRANSLATION_SIMILARITY_THRESHOLD = 0.85
MIN_QUOTE_WORD_COUNT = 10
MIN_QUOTES_PER_THEME = 5
MIN_TOTAL_QUOTES = 35
MIN_CITATIONS_IN_ESSAY = 10
MIN_QUOTES_PER_SECTION = 2

# --- PDF Configuration ----------------------------------------------------


@dataclass(frozen=True)
class PDFConfig:
    """Configuration for PDF generation."""

    page_size: str = "Letter"
    margin_inches: float = 1.0
    font_family: str = "Times New Roman"
    font_size_pt: int = 12
    line_spacing: float = 2.0
    paragraph_indent_inches: float = 0.5
    text_align: str = "justify"


PDF_CONFIG = PDFConfig()

# --- Essay Requirements (Defaults) ----------------------------------------

DEFAULT_ESSAY_REQUIREMENTS: dict[str, int | dict[str, int]] = {
    "total_word_min": 1500,
    "total_word_max": 2900,
    "page_target_min": 9,
    "page_target_max": 11,
    "summary_word_min": 180,
    "summary_word_max": 220,
    "section_defaults": {
        "introduction": 500,
        "body": 800,
        "conclusion": 500,
    },
}

# --- Logging Configuration ------------------------------------------------

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
MOCK_CLAUDE = os.getenv("MOCK_CLAUDE", "false").lower() == "true"

# --- Character Name Maps (for Mandarin translation) -----------------------

MANDARIN_NAMES_FILE = DATA_DIR / "mandarin_names.json"

# --- Known English Names (for translation eval T-001) ---------------------

KNOWN_ENGLISH_NAMES: set[str] = {
    "Gatsby",
    "Nick",
    "Carraway",
    "Daisy",
    "Buchanan",
    "Tom",
    "Jordan",
    "Baker",
    "Myrtle",
    "Wilson",
    "George",
    "Wolfsheim",
    "Meyer",
    "Fitzgerald",
    "Owl",
    "Eyes",
    "Eckleburg",
    "Scribner",
    "Scott",
    "Chapter",
}
