"""Unit tests for planner evaluation."""

import pytest

from src.evals.planner_eval import eval_plan
from src.models.enums import MetaphorTheme
from src.models.planning import EssayPlan, EssayRequirements, SectionPlan
from src.models.research import Quote, ResearchOutput


@pytest.fixture
def full_essay_plan(sample_quotes):
    """Create a complete, valid essay plan."""
    return EssayPlan(
        thesis=(
            "Through the recurring imagery of the green light, the eyes of Eckleburg, "
            "and the valley of ashes, Fitzgerald constructs a devastating critique of "
            "the American Dream that reveals its fundamental hollowness."
        ),
        sections=[
            SectionPlan(
                section_id="intro",
                section_type="introduction",
                title="Introduction",
                themes=[MetaphorTheme.GREEN_LIGHT],
                assigned_quotes=sample_quotes[:2],
                word_target=400,
                requirements="Present thesis",
                thesis="test thesis",
            ),
            SectionPlan(
                section_id="body_1",
                section_type="body",
                title="The Green Light and the Eyes",
                themes=[MetaphorTheme.GREEN_LIGHT, MetaphorTheme.ECKLEBURG_EYES],
                assigned_quotes=sample_quotes[0:3],
                word_target=600,
                requirements="Analyze hope vs judgment",
                thesis="test thesis",
            ),
            SectionPlan(
                section_id="body_2",
                section_type="body",
                title="Geography of Class",
                themes=[MetaphorTheme.VALLEY_OF_ASHES, MetaphorTheme.EAST_WEST_EGG],
                assigned_quotes=sample_quotes[2:5],
                word_target=600,
                requirements="Analyze spatial metaphors",
                thesis="test thesis",
            ),
            SectionPlan(
                section_id="body_3",
                section_type="body",
                title="Atmosphere and Spectacle",
                themes=[MetaphorTheme.GATSBYS_PARTIES, MetaphorTheme.WEATHER, MetaphorTheme.COLORS],
                assigned_quotes=sample_quotes[4:7],
                word_target=600,
                requirements="Analyze sensory imagery",
                thesis="test thesis",
            ),
            SectionPlan(
                section_id="conclusion",
                section_type="conclusion",
                title="Conclusion",
                themes=[MetaphorTheme.GREEN_LIGHT],
                assigned_quotes=sample_quotes[0:2],
                word_target=400,
                requirements="Synthesize argument",
                thesis="test thesis",
            ),
        ],
    )


class TestPlannerEval:
    def test_valid_plan_passes_most_checks(
        self, full_essay_plan, sample_research_output, sample_requirements
    ):
        result = eval_plan(full_essay_plan, sample_research_output, sample_requirements)
        # P-001 through P-004 should pass
        p001 = [c for c in result.checks if c.id == "P-001"]
        assert p001[0].passed  # thesis >20 words

        p002 = [c for c in result.checks if c.id == "P-002"]
        assert p002[0].passed  # has introduction

        p003 = [c for c in result.checks if c.id == "P-003"]
        assert p003[0].passed  # has conclusion

        p004 = [c for c in result.checks if c.id == "P-004"]
        assert p004[0].passed  # all themes assigned

    def test_short_thesis_fails(self, sample_research_output, sample_requirements):
        plan = EssayPlan(thesis="Short thesis.", sections=[])
        result = eval_plan(plan, sample_research_output, sample_requirements)
        p001 = [c for c in result.checks if c.id == "P-001"]
        assert p001[0].passed is False

    def test_missing_intro_fails(self, sample_research_output, sample_requirements, sample_quotes):
        plan = EssayPlan(
            thesis="A sufficiently long thesis statement for the essay plan here",
            sections=[
                SectionPlan(
                    section_id="body_1",
                    section_type="body",
                    title="Body",
                    themes=[],
                    assigned_quotes=sample_quotes[:2],
                    word_target=2500,
                    requirements="test",
                    thesis="test",
                ),
            ],
        )
        result = eval_plan(plan, sample_research_output, sample_requirements)
        p002 = [c for c in result.checks if c.id == "P-002"]
        assert p002[0].passed is False
