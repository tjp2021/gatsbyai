"""Text processing utilities. Pure functions, no side effects."""

import re
import unicodedata


def normalize_for_matching(text: str) -> str:
    """Normalize text for quote matching.

    Handles unicode quote variants, em/en dashes, and whitespace
    normalization so that quotes extracted by the LLM can be matched
    against the source text regardless of encoding differences.
    """
    # Normalize unicode to NFC form
    text = unicodedata.normalize("NFC", text)

    # Normalize unicode quotes to ASCII
    text = text.replace("\u201c", '"').replace("\u201d", '"')  # smart double quotes
    text = text.replace("\u2018", "'").replace("\u2019", "'")  # smart single quotes

    # Normalize dashes
    text = text.replace("\u2014", "--")  # em dash
    text = text.replace("\u2013", "-")  # en dash

    # Normalize ellipsis
    text = text.replace("\u2026", "...")

    # Collapse all whitespace (newlines, tabs, multiple spaces) to single space
    text = " ".join(text.split())

    # Lowercase for case-insensitive matching
    text = text.lower()

    return text


def quote_exists_in_source(quote: str, source: str) -> bool:
    """Check if quote exists in source text after normalization."""
    normalized_quote = normalize_for_matching(quote)
    normalized_source = normalize_for_matching(source)
    return normalized_quote in normalized_source


def word_count(text: str) -> int:
    """Count words in text. Splits on whitespace."""
    return len(text.split())


def extract_quotes_from_essay(essay_text: str) -> list[str]:
    """Extract all quoted passages from an essay.

    Finds text enclosed in double quotes (both smart and ASCII).
    Returns the raw quoted strings without the quote characters.
    Filters out very short matches (< 5 words) that are likely
    not Gatsby quotes but rather terms like "the American Dream".
    """
    # Normalize smart quotes to ASCII for uniform extraction
    normalized = essay_text.replace("\u201c", '"').replace("\u201d", '"')

    # Find all double-quoted strings
    pattern = r'"([^"]+)"'
    matches = re.findall(pattern, normalized)

    # Filter to substantive quotes (5+ words)
    quotes = [m.strip() for m in matches if len(m.split()) >= 5]

    return quotes


def extract_cited_quotes_from_essay(essay_text: str) -> list[str]:
    """Extract quoted passages that are followed by a (Chapter N) citation.

    Only these are claims to be from the novel. Other quoted text
    may be analytical phrases and shouldn't be verified against source.
    """
    normalized = essay_text.replace("\u201c", '"').replace("\u201d", '"')
    pattern = r'"([^"]{20,})"\s*\(Fitzgerald,\s*ch\.\s*\d+\)'
    matches = re.findall(pattern, normalized)
    return [m.strip() for m in matches]


def extract_citations(text: str) -> list[str]:
    """Extract all MLA citations (Fitzgerald, ch. N) from text.

    Returns list of citation strings like ["ch. 1", "ch. 3"].
    """
    pattern = r"\(Fitzgerald,\s*ch\.\s*(\d+)\)"
    matches = re.findall(pattern, text)
    return [f"ch. {m}" for m in matches]


def count_citations(text: str) -> int:
    """Count the number of (Chapter N) citations in text."""
    return len(extract_citations(text))


def estimate_page_count(
    word_count_val: int,
    font_size_pt: int = 12,
    line_spacing: float = 2.0,
) -> float:
    """Estimate page count for double-spaced, 12pt Times New Roman.

    Standard: 250 words/page.
    """
    words_per_page = 250
    return word_count_val / words_per_page


def trim_essay_to_word_limit(essay_text: str, max_words: int = 2500) -> str:
    """Hard-trim essay to max_words by removing paragraphs from the end.

    Preserves the conclusion section if possible by trimming body paragraphs.
    Cuts at paragraph boundaries to keep the essay coherent.
    """
    current_words = word_count(essay_text)
    if current_words <= max_words:
        return essay_text

    # Split into paragraphs
    paragraphs = essay_text.split("\n\n")

    # Find the conclusion section (last ## heading)
    conclusion_start = -1
    for i, p in enumerate(paragraphs):
        if p.strip().startswith("##"):
            conclusion_start = i

    # Build essay keeping paragraphs until we exceed the limit
    # Reserve conclusion paragraphs
    if conclusion_start > 0:
        conclusion_paras = paragraphs[conclusion_start:]
        body_paras = paragraphs[:conclusion_start]
    else:
        conclusion_paras = []
        body_paras = paragraphs

    conclusion_text = "\n\n".join(conclusion_paras)
    conclusion_words = word_count(conclusion_text)
    remaining_budget = max_words - conclusion_words

    # Keep body paragraphs until budget exhausted
    kept = []
    running_count = 0
    for p in body_paras:
        p_words = word_count(p)
        if running_count + p_words <= remaining_budget:
            kept.append(p)
            running_count += p_words
        else:
            # If this is a section header, skip the whole section
            if p.strip().startswith("##"):
                break
            # Otherwise keep partial section but stop
            kept.append(p)
            break

    result = "\n\n".join(kept + conclusion_paras)
    return result


def contains_english_words(text: str, known_names: set[str] | None = None) -> list[str]:
    """Find English words (>5 chars) in text that aren't known proper names.

    Used for translation eval T-001 to detect untranslated passages.
    """
    if known_names is None:
        known_names = set()

    # Words that commonly appear in translated academic texts
    ALLOWED_TERMS = {
        "chapter", "gatsby", "fitzgerald", "american", "dream",
        "capitulo", "capítulo",  # Spanish citation format
        # Common Spanish words that look English
        "simbolismo", "metáfora", "imaginería", "alegoría",
    }

    # Simple heuristic: find words matching Latin alphabet, >5 chars
    words = re.findall(r"\b[A-Za-z]{6,}\b", text)

    # Filter out known English names and allowed terms
    names_lower = {n.lower() for n in known_names}
    allowed_lower = {t.lower() for t in ALLOWED_TERMS}
    suspicious = [
        w for w in words
        if w.lower() not in names_lower and w.lower() not in allowed_lower
    ]

    return suspicious
