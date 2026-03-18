"""Writing evaluations: W-001 through W-103."""

import logging
import re

from src.config import MIN_CITATIONS_IN_ESSAY, MIN_QUOTES_PER_SECTION
from src.models.enums import MetaphorTheme
from src.models.eval_types import Check, EvalResult
from src.models.research import ResearchOutput
from src.models.writing import WritingOutput
from src.utils.text import (
    extract_cited_quotes_from_essay,
    extract_quotes_from_essay,
    normalize_for_matching,
    word_count,
    estimate_page_count,
)

logger = logging.getLogger(__name__)


def eval_writing(
    output: WritingOutput,
    research: ResearchOutput,
    gatsby_text: str,
) -> EvalResult:
    """Run all writing eval checks.

    Args:
        output: The complete writing output.
        research: Research output for cross-referencing.
        gatsby_text: Full Gatsby text for verification.

    Returns:
        EvalResult with all check outcomes (including weak_themes if W-009 fails).
    """
    checks: list[Check] = []
    weak_themes: list[MetaphorTheme] = []
    normalized_source = normalize_for_matching(gatsby_text)

    # W-001: Essay word count (2300-2700 = ~10 pages double-spaced)
    essay_words = word_count(output.essay_text)
    checks.append(
        Check(
            id="W-001",
            name="Essay word count 2500-2900",
            passed=2500 <= essay_words <= 2900,
            critical=True,
            reasoning=f"Essay has {essay_words} words (range: 2500-2900)",
            suggestion=(
                f"{'Expand' if essay_words < 2500 else 'Trim'} "
                f"essay to 2500-2900 words"
            ),
        )
    )

    # W-001b: Essay page count (9-11 pages at 250 w/p standard)
    pages = estimate_page_count(essay_words)
    checks.append(
        Check(
            id="W-001b",
            name="Essay 9-11 pages",
            passed=9 <= pages <= 11,
            critical=False,  # Advisory — word count is the real gate
            reasoning=f"Estimated {pages:.1f} pages (range: 9-11)",
            suggestion="Adjust essay length to target ~10 pages (~250 words/page)",
        )
    )

    # W-002: Summary word count (180-220)
    summary_words = word_count(output.summary)
    checks.append(
        Check(
            id="W-002",
            name="Summary word count 180-220",
            passed=180 <= summary_words <= 220,
            critical=True,
            reasoning=f"Summary has {summary_words} words (range: 180-220)",
            suggestion=(
                f"{'Expand' if summary_words < 180 else 'Trim'} "
                f"summary to 180-220 words"
            ),
        )
    )

    # W-003: Has thesis (heuristic fallback: check for thesis keywords)
    thesis_indicators = ["thesis", "argue", "demonstrates", "reveals", "contends"]
    intro_text = output.essay_text[:1500].lower()
    has_thesis_indicator = any(word in intro_text for word in thesis_indicators)
    checks.append(
        Check(
            id="W-003",
            name="Has thesis in introduction",
            passed=has_thesis_indicator,
            critical=True,
            reasoning=(
                "Thesis indicators found in introduction"
                if has_thesis_indicator
                else "No thesis indicators found in introduction"
            ),
            suggestion="Ensure the introduction contains a clear thesis statement",
        )
    )

    # W-004: Citation count (10+)
    citation_pattern = r"\(Fitzgerald,\s*ch\.\s*\d+\)"
    citations = re.findall(citation_pattern, output.essay_text)
    checks.append(
        Check(
            id="W-004",
            name=f"{MIN_CITATIONS_IN_ESSAY}+ citations",
            passed=len(citations) >= MIN_CITATIONS_IN_ESSAY,
            critical=True,
            reasoning=f"Found {len(citations)} citations (minimum {MIN_CITATIONS_IN_ESSAY})",
            suggestion=f"Add more MLA citations (Fitzgerald, ch. N) — need at least {MIN_CITATIONS_IN_ESSAY}",
        )
    )

    # W-005: All cited quoted text verified against source
    # Only verify quotes followed by (Chapter N) — those claim to be from the novel
    essay_quotes = extract_cited_quotes_from_essay(output.essay_text)
    for eq in essay_quotes:
        normalized_eq = normalize_for_matching(eq)
        exists = normalized_eq in normalized_source
        if not exists:
            words = normalized_eq.split()
            if len(words) >= 8:
                snippet = " ".join(words[:8])
                exists = snippet in normalized_source
        checks.append(
            Check(
                id="W-005",
                name="Quote verified in source",
                passed=exists,
                critical=True,
                reasoning=(
                    f"'{eq[:50]}...' {'verified' if exists else 'NOT FOUND'} in source"
                ),
                suggestion="Remove or correct this quote -- not found in source text",
            )
        )

    # W-006: Uses quotes from ResearchOutput
    research_quote_texts = {normalize_for_matching(q.text) for q in research.quotes}
    normalized_essay = normalize_for_matching(output.essay_text)
    used_research_quotes = sum(
        1 for rq in research_quote_texts if rq in normalized_essay
    )
    checks.append(
        Check(
            id="W-006",
            name="Uses research quotes",
            passed=used_research_quotes >= 5,
            critical=True,
            reasoning=f"Uses {used_research_quotes} quotes from research output",
            suggestion="Incorporate more quotes from the research phase",
        )
    )

    # W-007: No hallucinated quotes (cited quotes not in source and not in research)
    for eq in essay_quotes:
        normalized_eq = normalize_for_matching(eq)
        in_source = normalized_eq in normalized_source
        if not in_source:
            words = normalized_eq.split()
            if len(words) >= 8:
                snippet = " ".join(words[:8])
                in_source = snippet in normalized_source
        in_research = any(
            normalized_eq in normalize_for_matching(rq.text) or
            normalize_for_matching(rq.text) in normalized_eq
            for rq in research.quotes
        )
        if not in_source and not in_research:
            checks.append(
                Check(
                    id="W-007",
                    name="No hallucinated quotes",
                    passed=False,
                    critical=True,
                    reasoning=(
                        f"Quote '{eq[:50]}...' not found in source or research output"
                    ),
                    suggestion="Remove this hallucinated quote",
                )
            )

    # W-008: Summary captures argument (heuristic fallback)
    thesis_words_set = set(output.thesis.lower().split())
    summary_words_set = set(output.summary.lower().split())
    stop_words = {"the", "a", "an", "is", "are", "was", "were", "of", "in", "to", "and", "that"}
    thesis_keywords = thesis_words_set - stop_words
    overlap = thesis_keywords & summary_words_set
    overlap_ratio = len(overlap) / max(len(thesis_keywords), 1)
    checks.append(
        Check(
            id="W-008",
            name="Summary captures argument",
            passed=overlap_ratio >= 0.3,
            critical=True,
            reasoning=(
                f"Summary shares {len(overlap)}/{len(thesis_keywords)} "
                f"thesis keywords ({overlap_ratio:.0%})"
            ),
            suggestion="Revise summary to better reflect the essay's thesis and main points",
        )
    )

    # W-009: Themes have sufficient evidence (2+ quotes per theme in essay)
    for theme in MetaphorTheme:
        theme_quotes = [q for q in research.quotes if q.theme == theme]
        used_count = 0
        for q in theme_quotes:
            nq = normalize_for_matching(q.text)
            if nq in normalized_essay:
                used_count += 1
            else:
                words = nq.split()
                if len(words) >= 8 and " ".join(words[:8]) in normalized_essay:
                    used_count += 1
        passed = used_count >= MIN_QUOTES_PER_SECTION
        if not passed:
            weak_themes.append(theme)
        checks.append(
            Check(
                id="W-009",
                name=f"Theme '{theme.value}' has evidence",
                passed=passed,
                critical=True,
                reasoning=f"{theme.value}: {used_count} quotes used in essay",
                suggestion=f"Add more quotes supporting the {theme.value} theme",
            )
        )

    # W-101: Coherent structure (non-critical, requires LLM)
    # TODO: Implement LLM-based structure check

    # W-102: Academic tone (non-critical, requires LLM)
    # TODO: Implement LLM-based tone check

    # W-103: Good transitions (non-critical, requires LLM)
    # TODO: Implement LLM-based transition check

    return EvalResult(checks=checks, weak_themes=weak_themes)
