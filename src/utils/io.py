"""File I/O helpers. Handles reading source data and saving outputs."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from src.config import DATA_DIR, OUTPUTS_DIR

logger = logging.getLogger(__name__)


def load_gatsby_text() -> str:
    """Load the full text of The Great Gatsby from data/gatsby.txt.

    Returns:
        The complete text as a single string.

    Raises:
        FileNotFoundError: If data/gatsby.txt does not exist.
    """
    gatsby_path = DATA_DIR / "gatsby.txt"
    if not gatsby_path.exists():
        raise FileNotFoundError(
            f"Gatsby text not found at {gatsby_path}. "
            "Place the full text of The Great Gatsby (Project Gutenberg) "
            "at data/gatsby.txt."
        )
    return gatsby_path.read_text(encoding="utf-8")


def load_gatsby_chapter(chapter: int) -> str:
    """Load a single chapter from data/gatsby_chapters/.

    Args:
        chapter: Chapter number (1-9).

    Returns:
        The chapter text as a string.

    Raises:
        ValueError: If chapter is not 1-9.
        FileNotFoundError: If the chapter file does not exist.
    """
    if not (1 <= chapter <= 9):
        raise ValueError(f"Chapter must be 1-9, got {chapter}")

    chapter_path = DATA_DIR / "gatsby_chapters" / f"chapter_{chapter}.txt"
    if not chapter_path.exists():
        raise FileNotFoundError(
            f"Chapter file not found at {chapter_path}. "
            "Run scripts/split_chapters.py to generate chapter files."
        )
    return chapter_path.read_text(encoding="utf-8")


def load_mandarin_names() -> dict[str, dict[str, str]]:
    """Load Mandarin character name transliteration map.

    Returns:
        Dict with keys "full_names", "short_names", "author",
        each mapping English -> Mandarin.

    Raises:
        FileNotFoundError: If data/mandarin_names.json does not exist.
    """
    names_path = DATA_DIR / "mandarin_names.json"
    if not names_path.exists():
        raise FileNotFoundError(f"Mandarin names file not found at {names_path}")

    with open(names_path, encoding="utf-8") as f:
        return json.load(f)


def _timestamp() -> str:
    """Generate a timestamp string for filenames."""
    return datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")


def save_output(content: str, subdir: str, prefix: str, extension: str = "md") -> Path:
    """Save content to an output file with timestamp.

    Args:
        content: The text content to save.
        subdir: Subdirectory under outputs/ (e.g., "research", "drafts", "final").
        prefix: Filename prefix (e.g., "draft", "quotes").
        extension: File extension without dot (default "md").

    Returns:
        Path to the saved file.
    """
    output_dir = OUTPUTS_DIR / subdir
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{prefix}_{_timestamp()}.{extension}"
    filepath = output_dir / filename

    filepath.write_text(content, encoding="utf-8")
    logger.info(f"Saved output to {filepath}")
    return filepath


def save_json_output(data: dict | list, subdir: str, prefix: str) -> Path:
    """Save JSON data to an output file with timestamp.

    Args:
        data: The data to serialize as JSON.
        subdir: Subdirectory under outputs/.
        prefix: Filename prefix.

    Returns:
        Path to the saved file.
    """
    output_dir = OUTPUTS_DIR / subdir
    output_dir.mkdir(parents=True, exist_ok=True)

    filename = f"{prefix}_{_timestamp()}.json"
    filepath = output_dir / filename

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    logger.info(f"Saved JSON output to {filepath}")
    return filepath


def load_prompt(filename: str) -> str:
    """Load a prompt template from the prompts/ directory.

    Args:
        filename: Relative path within prompts/ (e.g., "research/extract_quotes.txt").

    Returns:
        The prompt template as a string.

    Raises:
        FileNotFoundError: If the prompt file does not exist.
    """
    from src.config import PROMPTS_DIR

    prompt_path = PROMPTS_DIR / filename
    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt template not found at {prompt_path}")
    return prompt_path.read_text(encoding="utf-8")
