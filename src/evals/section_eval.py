"""Section writer evaluations: S-001 through S-102."""

import logging
import re

from src.models.eval_types import Check, EvalResult
from src.models.planning import SectionPlan
from src.models.writing import SectionOutput
from src.utils.text import normalize_for_matching, word_count

logger = logging.getLogger(__name__)


def eval_section(
    output: SectionOutput,
    plan: SectionPlan,
    gatsby_text: str,
) -> EvalResult:
    """Run all section writer eval checks.

    Args:
        output: The section writer's output.
        plan: The section plan for cross-referencing.
        gatsby_text: Full Gatsby text for quote verification.

    Returns:
        EvalResult with all check outcomes.
    """
    checks: list[Check] = []
    normalized_source = normalize_for_matching(gatsby_text)

    # S-001: Word count within 20% of target
    actual_words = word_count(output.content)
    target = plan.word_target
    lower_bound = int(target * 0.8)
    upper_bound = int(target * 1.2)
    in_range = lower_bound <= actual_words <= upper_bound
    checks.append(
        Check(
            id="S-001",
            name="Word count within 20% of target",
            passed=in_range,
            critical=True,
            reasoning=(
                f"Actual: {actual_words} words, Target: {target} "
                f"(range: {lower_bound}-{upper_bound})"
            ),
            suggestion=(
                f"{'Add more' if actual_words < lower_bound else 'Reduce'} "
                f"content to hit {target} words (+/- 20%)"
            ),
        )
    )

    # S-002: Uses all assigned quotes
    normalized_content = normalize_for_matching(output.content)
    for quote in plan.assigned_quotes:
        normalized_quote = normalize_for_matching(quote.text)
        found = normalized_quote in normalized_content
        if not found:
            # Fuzzy: check first 8 words (handles minor trimming)
            words = normalized_quote.split()
            if len(words) >= 8:
                snippet = " ".join(words[:8])
                found = snippet in normalized_content
        checks.append(
            Check(
                id="S-002",
                name="Uses assigned quote",
                passed=found,
                critical=True,
                reasoning=(
                    f"Quote '{quote.text[:50]}...' "
                    f"{'found' if found else 'NOT FOUND'} in section"
                ),
                suggestion=f"Include this assigned quote VERBATIM: \"{quote.text[:80]}...\"",
            )
        )

    # S-003: No hallucinated quotes (cited quoted passages must exist in source)
    # Only verify quotes that are followed by a (Chapter N) citation — these are
    # claimed to be from the novel. Other quoted text may be analytical phrases.
    cited_quotes = re.findall(
        r'"([^"]{20,})"\s*\(Fitzgerald,\s*ch\.\s*\d+\)', output.content
    )
    for passage in cited_quotes:
        normalized_passage = normalize_for_matching(passage)
        exists = normalized_passage in normalized_source
        if not exists:
            words = normalized_passage.split()
            if len(words) >= 8:
                snippet = " ".join(words[:8])
                exists = snippet in normalized_source
        checks.append(
            Check(
                id="S-003",
                name="No hallucinated quotes",
                passed=exists,
                critical=True,
                reasoning=(
                    f"Quote '{passage[:50]}...' "
                    f"{'verified' if exists else 'NOT FOUND'} in source text"
                ),
                suggestion="Remove this quote -- it does not exist in the source text",
            )
        )

    # S-004: Has citations -- at least one (Chapter X) citation
    citation_pattern = r"\(Fitzgerald,\s*ch\.\s*\d+\)"
    citations = re.findall(citation_pattern, output.content)
    checks.append(
        Check(
            id="S-004",
            name="Has citations",
            passed=len(citations) >= 1,
            critical=True,
            reasoning=f"Found {len(citations)} citation(s)",
            suggestion="Add MLA citations (Fitzgerald, ch. N) after quotes",
        )
    )

    # S-101: Follows claim-evidence-analysis (non-critical, requires LLM)
    # TODO: Implement LLM-based structure check

    # S-102: Academic tone (non-critical, requires LLM)
    # TODO: Implement LLM-based tone check

    return EvalResult(checks=checks)
