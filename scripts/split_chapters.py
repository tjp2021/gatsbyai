#!/usr/bin/env python3
"""Split the full Gatsby text into individual chapter files.

Usage: python scripts/split_chapters.py

Reads data/gatsby.txt and produces data/gatsby_chapters/chapter_1.txt through chapter_9.txt.
Strips Project Gutenberg header/footer. Chapters are delimited by centered Roman numerals.
"""

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
GATSBY_FILE = PROJECT_ROOT / "data" / "gatsby.txt"
CHAPTERS_DIR = PROJECT_ROOT / "data" / "gatsby_chapters"

# Roman numeral values for I through IX
ROMAN_ORDER = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]


def split_chapters() -> None:
    """Split gatsby.txt into individual chapter files."""
    if not GATSBY_FILE.exists():
        print(f"Error: {GATSBY_FILE} not found.")
        sys.exit(1)

    text = GATSBY_FILE.read_text(encoding="utf-8")
    lines = text.split("\n")

    # Find Gutenberg markers
    start_idx = None
    end_idx = None
    for i, line in enumerate(lines):
        if "*** START OF THE PROJECT GUTENBERG EBOOK" in line:
            start_idx = i + 1
        if "*** END OF THE PROJECT GUTENBERG EBOOK" in line:
            end_idx = i
            break

    if start_idx is None or end_idx is None:
        print("Warning: Could not find Gutenberg markers, using full text.")
        start_idx = 0
        end_idx = len(lines)

    body_lines = lines[start_idx:end_idx]

    # Find chapter heading lines: lines that are mostly whitespace + a Roman numeral
    # Pattern: lots of leading spaces, then I/II/III/IV/V/VI/VII/VIII/IX, then end of line
    chapter_pattern = re.compile(r"^\s{10,}(I{1,3}|IV|VI{0,3}|IX|V)\s*$")

    chapter_positions: list[tuple[int, str]] = []
    for i, line in enumerate(body_lines):
        m = chapter_pattern.match(line)
        if m:
            numeral = m.group(1).strip()
            if numeral in ROMAN_ORDER:
                chapter_positions.append((i, numeral))

    # Validate we found exactly 9 chapters in order
    if len(chapter_positions) != 9:
        print(f"Warning: Found {len(chapter_positions)} chapter markers, expected 9.")
        print(f"Markers: {[(pos, num) for pos, num in chapter_positions]}")
        # Try to continue anyway

    CHAPTERS_DIR.mkdir(parents=True, exist_ok=True)

    for idx in range(len(chapter_positions)):
        chapter_num = idx + 1
        start_line = chapter_positions[idx][0]

        # Chapter content starts after the heading line (skip the numeral + blank lines)
        content_start = start_line + 1

        # Chapter ends at the next chapter heading, or at end of body
        if idx + 1 < len(chapter_positions):
            content_end = chapter_positions[idx + 1][0]
        else:
            content_end = len(body_lines)

        chapter_text = "\n".join(body_lines[content_start:content_end]).strip()
        output_path = CHAPTERS_DIR / f"chapter_{chapter_num}.txt"
        output_path.write_text(chapter_text, encoding="utf-8")

        word_count = len(chapter_text.split())
        print(f"Wrote {output_path.name} ({word_count:,} words)")

    print(f"\nDone: {len(chapter_positions)} chapters written to {CHAPTERS_DIR}")


if __name__ == "__main__":
    split_chapters()
