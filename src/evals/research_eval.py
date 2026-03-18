"""Research agent evaluations: R-001 through R-102."""

import logging

from src.config import MIN_QUOTES_PER_THEME, MIN_TOTAL_QUOTES
from src.models.enums import MetaphorTheme
from src.models.eval_types import Check, EvalResult
from src.models.research import ResearchOutput
from src.utils.text import normalize_for_matching

logger = logging.getLogger(__name__)


def eval_research(output: ResearchOutput, gatsby_text: str) -> EvalResult:
    """Run all research eval checks.

    Args:
        output: The research agent's output.
        gatsby_text: Full text of The Great Gatsby (for quote verification).

    Returns:
        EvalResult with all check outcomes.
    """
    checks: list[Check] = []
    normalized_source = normalize_for_matching(gatsby_text)

    # R-001: Each quote must exist verbatim in source text
    for quote in output.quotes:
        normalized_quote = normalize_for_matching(quote.text)
        exists = normalized_quote in normalized_source
        checks.append(
            Check(
                id="R-001",
                name="Quote exists in source",
                passed=exists,
                critical=True,
                reasoning=(
                    f"Quote '{quote.text[:60]}...' "
                    f"{'found' if exists else 'NOT FOUND'} in source"
                ),
                suggestion=f"This quote is NOT verbatim. Copy it EXACTLY from the source text.",
            )
        )

    # R-002: Covers all 7 themes
    themes_found = {q.theme for q in output.quotes}
    required_themes = set(MetaphorTheme)
    missing_themes = required_themes - themes_found
    checks.append(
        Check(
            id="R-002",
            name="Covers all 7 themes",
            passed=len(missing_themes) == 0,
            critical=True,
            reasoning=(
                f"Missing themes: {[t.value for t in missing_themes]}"
                if missing_themes
                else "All themes covered"
            ),
            suggestion=(
                f"Add quotes for: {', '.join(t.value for t in missing_themes)}"
                if missing_themes
                else ""
            ),
        )
    )

    # R-003: Minimum quotes per theme
    for theme in required_themes:
        count = len([q for q in output.quotes if q.theme == theme])
        checks.append(
            Check(
                id="R-003",
                name=f"Min {MIN_QUOTES_PER_THEME} quotes for {theme.value}",
                passed=count >= MIN_QUOTES_PER_THEME,
                critical=True,
                reasoning=f"{theme.value}: {count}/{MIN_QUOTES_PER_THEME} quotes",
                suggestion=(
                    f"Add {MIN_QUOTES_PER_THEME - count} more EXACT quotes for {theme.value}"
                    if count < MIN_QUOTES_PER_THEME
                    else ""
                ),
            )
        )

    # R-004: Minimum total quotes
    total = len(output.quotes)
    checks.append(
        Check(
            id="R-004",
            name=f"Minimum {MIN_TOTAL_QUOTES} total quotes",
            passed=total >= MIN_TOTAL_QUOTES,
            critical=True,
            reasoning=f"Total quotes: {total}/{MIN_TOTAL_QUOTES}",
            suggestion=(
                f"Add {MIN_TOTAL_QUOTES - total} more quotes"
                if total < MIN_TOTAL_QUOTES
                else ""
            ),
        )
    )

    # R-005: Each quote has chapter reference (1-9)
    for quote in output.quotes:
        has_chapter = isinstance(quote.chapter, int) and 1 <= quote.chapter <= 9
        checks.append(
            Check(
                id="R-005",
                name="Has chapter reference",
                passed=has_chapter,
                critical=True,
                reasoning=f"Chapter: {quote.chapter}",
                suggestion="Add chapter number (1-9) for this quote",
            )
        )

    # R-102: Quotes are substantive (non-critical)
    for quote in output.quotes:
        wc = len(quote.text.split())
        checks.append(
            Check(
                id="R-102",
                name="Quote is substantive",
                passed=wc >= 10,
                critical=False,
                reasoning=f"Quote has {wc} words (minimum 10)",
                suggestion="Choose a longer, more substantive quote",
            )
        )

    return EvalResult(checks=checks)
