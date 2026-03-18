"""Unit tests for section writer evaluation."""

import pytest

from src.evals.section_eval import eval_section
from src.models.enums import MetaphorTheme
from src.models.planning import SectionPlan
from src.models.research import Quote
from src.models.writing import SectionOutput


class TestSectionEval:
    def test_word_count_within_range(self, gatsby_text):
        """S-001: Section within 20% of target passes."""
        plan = SectionPlan(
            section_id="test",
            section_type="body",
            title="Test",
            themes=[MetaphorTheme.GREEN_LIGHT],
            assigned_quotes=[],
            word_target=100,
            requirements="test",
            thesis="test",
        )
        # 80-120 words should pass for target of 100
        content = " ".join(["word"] * 100)
        output = SectionOutput(
            section_id="test",
            section_type="body",
            title="Test",
            content=content,
        )
        result = eval_section(output, plan, gatsby_text)
        s001 = [c for c in result.checks if c.id == "S-001"]
        assert s001[0].passed is True

    def test_word_count_too_short_fails(self, gatsby_text):
        """S-001: Section far below target fails."""
        plan = SectionPlan(
            section_id="test",
            section_type="body",
            title="Test",
            themes=[],
            assigned_quotes=[],
            word_target=500,
            requirements="test",
            thesis="test",
        )
        output = SectionOutput(
            section_id="test",
            section_type="body",
            title="Test",
            content="Very short section.",
        )
        result = eval_section(output, plan, gatsby_text)
        s001 = [c for c in result.checks if c.id == "S-001"]
        assert s001[0].passed is False

    def test_citations_detected(self, gatsby_text):
        """S-004: Section with citations passes."""
        plan = SectionPlan(
            section_id="test",
            section_type="body",
            title="Test",
            themes=[],
            assigned_quotes=[],
            word_target=10,
            requirements="test",
            thesis="test",
        )
        output = SectionOutput(
            section_id="test",
            section_type="body",
            title="Test",
            content="The quote (Fitzgerald, ch. 3) demonstrates the theme.",
        )
        result = eval_section(output, plan, gatsby_text)
        s004 = [c for c in result.checks if c.id == "S-004"]
        assert s004[0].passed is True
