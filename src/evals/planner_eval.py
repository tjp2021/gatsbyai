"""Planner agent evaluations: P-001 through P-102."""

import logging

from src.config import MIN_QUOTES_PER_SECTION
from src.models.enums import MetaphorTheme
from src.models.eval_types import Check, EvalResult
from src.models.planning import EssayPlan, EssayRequirements
from src.models.research import ResearchOutput

logger = logging.getLogger(__name__)


def eval_plan(
    output: EssayPlan,
    research: ResearchOutput,
    requirements: EssayRequirements,
) -> EvalResult:
    """Run all planner eval checks.

    All planner checks are deterministic -- no LLM needed.

    Args:
        output: The planner agent's output.
        research: Research output (for quote assignment verification).
        requirements: Essay requirements (for word target validation).

    Returns:
        EvalResult with all check outcomes.
    """
    checks: list[Check] = []

    # P-001: Has thesis statement (non-empty, >20 words)
    thesis_words = len(output.thesis.split())
    checks.append(
        Check(
            id="P-001",
            name="Has thesis statement",
            passed=thesis_words > 20,
            critical=True,
            reasoning=f"Thesis has {thesis_words} words (minimum 20)",
            suggestion="Provide a more developed thesis statement (>20 words)",
        )
    )

    # P-002: Has introduction section
    has_intro = output.introduction is not None
    checks.append(
        Check(
            id="P-002",
            name="Has introduction section",
            passed=has_intro,
            critical=True,
            reasoning=(
                "Introduction section found" if has_intro else "No introduction section"
            ),
            suggestion="Add a section with section_type='introduction'",
        )
    )

    # P-003: Has conclusion section
    has_conclusion = output.conclusion is not None
    checks.append(
        Check(
            id="P-003",
            name="Has conclusion section",
            passed=has_conclusion,
            critical=True,
            reasoning=(
                "Conclusion section found"
                if has_conclusion
                else "No conclusion section"
            ),
            suggestion="Add a section with section_type='conclusion'",
        )
    )

    # P-004: All themes assigned to at least one section
    assigned_themes = output.all_themes
    required_themes = set(MetaphorTheme)
    missing_themes = required_themes - assigned_themes
    checks.append(
        Check(
            id="P-004",
            name="All themes assigned",
            passed=len(missing_themes) == 0,
            critical=True,
            reasoning=(
                f"Missing themes: {[t.value for t in missing_themes]}"
                if missing_themes
                else "All 7 themes assigned"
            ),
            suggestion=(
                f"Assign these themes to sections: "
                f"{', '.join(t.value for t in missing_themes)}"
                if missing_themes
                else ""
            ),
        )
    )

    # P-005: Word targets sum to valid range
    total_target = output.total_word_target
    in_range = requirements.total_word_min <= total_target <= requirements.total_word_max
    checks.append(
        Check(
            id="P-005",
            name="Word targets in range",
            passed=in_range,
            critical=True,
            reasoning=(
                f"Total word target: {total_target} "
                f"(range: {requirements.total_word_min}-{requirements.total_word_max})"
            ),
            suggestion=(
                f"Adjust section word targets to sum to "
                f"{requirements.total_word_min}-{requirements.total_word_max}"
            ),
        )
    )

    # P-006: Each section has at least MIN_QUOTES_PER_SECTION quotes
    for section in output.sections:
        quote_count = len(section.assigned_quotes)
        checks.append(
            Check(
                id="P-006",
                name=f"Section '{section.section_id}' has quotes",
                passed=quote_count >= MIN_QUOTES_PER_SECTION,
                critical=True,
                reasoning=(
                    f"Section '{section.section_id}' has {quote_count} quotes "
                    f"(minimum {MIN_QUOTES_PER_SECTION})"
                ),
                suggestion=(
                    f"Assign at least {MIN_QUOTES_PER_SECTION} quotes to "
                    f"section '{section.section_id}'"
                ),
            )
        )

    # P-101: Balanced section lengths (non-critical)
    if output.sections and total_target > 0:
        for section in output.sections:
            proportion = section.word_target / total_target
            checks.append(
                Check(
                    id="P-101",
                    name=f"Section '{section.section_id}' balanced",
                    passed=proportion <= 0.4,
                    critical=False,
                    reasoning=(
                        f"Section '{section.section_id}' is {proportion:.0%} of total "
                        f"(max 40%)"
                    ),
                    suggestion="Redistribute word targets for better balance",
                )
            )

    # P-102: Logical theme grouping (non-critical, requires LLM)
    # TODO: Implement LLM-based theme grouping check

    return EvalResult(checks=checks)
