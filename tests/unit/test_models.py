"""Unit tests for data models."""

import pytest

from src.models.enums import MetaphorTheme
from src.models.errors import AgentError, APIError, EvalError, GatsbyAIError
from src.models.eval_types import Check, EvalResult, RetryFeedback
from src.models.planning import EssayPlan, EssayRequirements, SectionPlan
from src.models.research import Quote, ResearchOutput, TargetedSearchRequest
from src.models.writing import SectionOutput, WritingOutput
from src.models.critique import CritiqueIssue, CritiqueOutput
from src.models.translation import TranslationOutput


class TestMetaphorTheme:
    def test_has_seven_values(self):
        assert len(MetaphorTheme) == 7

    def test_string_values(self):
        assert MetaphorTheme.GREEN_LIGHT == "green_light"
        assert MetaphorTheme.ECKLEBURG_EYES == "eckleburg_eyes"
        assert MetaphorTheme.VALLEY_OF_ASHES == "valley_of_ashes"
        assert MetaphorTheme.EAST_WEST_EGG == "east_west_egg"
        assert MetaphorTheme.GATSBYS_PARTIES == "gatsbys_parties"
        assert MetaphorTheme.WEATHER == "weather"
        assert MetaphorTheme.COLORS == "colors"

    def test_from_string(self):
        assert MetaphorTheme("green_light") == MetaphorTheme.GREEN_LIGHT


class TestQuote:
    def test_valid_quote(self):
        q = Quote(
            text="test quote text here",
            theme=MetaphorTheme.GREEN_LIGHT,
            chapter=1,
            context="test context",
        )
        assert q.text == "test quote text here"
        assert q.chapter == 1

    def test_invalid_chapter_raises(self):
        with pytest.raises(ValueError, match="Chapter must be"):
            Quote(
                text="test", theme=MetaphorTheme.GREEN_LIGHT, chapter=0, context="test"
            )

    def test_chapter_too_high_raises(self):
        with pytest.raises(ValueError, match="Chapter must be"):
            Quote(
                text="test", theme=MetaphorTheme.GREEN_LIGHT, chapter=10, context="test"
            )

    def test_empty_text_raises(self):
        with pytest.raises(ValueError, match="cannot be empty"):
            Quote(
                text="", theme=MetaphorTheme.GREEN_LIGHT, chapter=1, context="test"
            )


class TestResearchOutput:
    def test_total_quotes(self, sample_quotes):
        output = ResearchOutput(quotes=sample_quotes)
        assert output.total_quotes == 7

    def test_themes_covered(self, sample_quotes):
        output = ResearchOutput(quotes=sample_quotes)
        assert len(output.themes_covered) == 7

    def test_quotes_by_theme(self, sample_quotes):
        output = ResearchOutput(quotes=sample_quotes)
        by_theme = output.quotes_by_theme
        assert len(by_theme[MetaphorTheme.GREEN_LIGHT]) == 1

    def test_quotes_by_chapter(self, sample_quotes):
        output = ResearchOutput(quotes=sample_quotes)
        by_chapter = output.quotes_by_chapter
        assert 9 in by_chapter


class TestEssayRequirements:
    def test_defaults(self):
        req = EssayRequirements()
        assert req.total_word_min == 1500
        assert req.total_word_max == 2900
        assert req.page_target_min == 9
        assert req.page_target_max == 11

    def test_section_defaults(self):
        req = EssayRequirements()
        assert "introduction" in req.section_defaults
        assert "body" in req.section_defaults
        assert "conclusion" in req.section_defaults


class TestSectionPlan:
    def test_valid_section_plan(self, sample_section_plan):
        assert sample_section_plan.section_type == "body"
        assert len(sample_section_plan.assigned_quotes) == 2

    def test_invalid_section_type_raises(self, sample_quotes):
        with pytest.raises(ValueError, match="section_type must be"):
            SectionPlan(
                section_id="test",
                section_type="invalid",
                title="Test",
                themes=[],
                assigned_quotes=[],
                word_target=500,
                requirements="test",
                thesis="test",
            )


class TestEssayPlan:
    def test_properties(self, sample_section_plan):
        plan = EssayPlan(
            thesis="Test thesis statement for the essay plan",
            sections=[sample_section_plan],
        )
        assert plan.total_word_target == 500
        assert plan.introduction is None
        assert plan.conclusion is None
        assert len(plan.body_sections) == 1


class TestWritingOutput:
    def test_auto_word_count(self):
        output = WritingOutput(
            essay_text="one two three four five",
            summary="one two three",
            thesis="test thesis",
        )
        assert output.word_count == 5
        assert output.summary_word_count == 3


class TestCritiqueOutput:
    def test_needs_revision(self, sample_critique_output):
        assert sample_critique_output.needs_revision is True

    def test_ready(self):
        output = CritiqueOutput(overall_assessment="ready")
        assert output.needs_revision is False

    def test_issue_count(self, sample_critique_output):
        assert sample_critique_output.issue_count == 2


class TestEvalResult:
    def test_all_passed(self):
        result = EvalResult(
            checks=[
                Check(id="T-1", name="test", passed=True, critical=True, reasoning="ok"),
            ]
        )
        assert result.all_passed is True
        assert result.all_critical_passed is True

    def test_critical_failure(self):
        result = EvalResult(
            checks=[
                Check(id="T-1", name="test", passed=False, critical=True, reasoning="fail"),
            ]
        )
        assert result.all_passed is False
        assert result.all_critical_passed is False
        assert len(result.failed_critical_checks) == 1

    def test_non_critical_failure(self):
        result = EvalResult(
            checks=[
                Check(id="T-1", name="critical", passed=True, critical=True, reasoning="ok"),
                Check(id="T-2", name="warn", passed=False, critical=False, reasoning="warn"),
            ]
        )
        assert result.all_passed is False
        assert result.all_critical_passed is True
        assert len(result.warnings) == 1

    def test_summary(self):
        result = EvalResult(
            checks=[
                Check(id="T-1", name="test", passed=True, critical=True, reasoning="ok"),
            ]
        )
        assert "1/1 passed" in result.summary


class TestErrors:
    def test_agent_error(self):
        err = AgentError("TestAgent", 3, "check failed")
        assert "TestAgent" in str(err)
        assert err.agent_name == "TestAgent"
        assert err.attempts == 3

    def test_eval_error(self):
        err = EvalError("R-001", "API timeout")
        assert "R-001" in str(err)

    def test_api_error(self):
        err = APIError("claude", 429, "rate limited", True)
        assert err.retryable is True
        assert err.status_code == 429

    def test_error_hierarchy(self):
        assert issubclass(AgentError, GatsbyAIError)
        assert issubclass(EvalError, GatsbyAIError)
        assert issubclass(APIError, GatsbyAIError)
        assert issubclass(GatsbyAIError, Exception)
