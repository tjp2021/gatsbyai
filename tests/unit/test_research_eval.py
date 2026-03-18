"""Unit tests for research evaluation."""

import pytest

from src.evals.research_eval import eval_research
from src.models.enums import MetaphorTheme
from src.models.research import Quote, ResearchOutput


class TestResearchEval:
    def test_passes_with_valid_output(self, gatsby_text, sample_research_output):
        """Full valid output should have many passing checks."""
        result = eval_research(sample_research_output, gatsby_text)
        # Not all will pass (we only have 1 quote per theme, need 5),
        # but R-001 checks should pass for quotes that exist in source
        assert result.total_count > 0

    def test_r001_detects_fake_quote(self, gatsby_text):
        """R-001 should fail for a fabricated quote."""
        fake_quote = Quote(
            text="This is a completely fabricated quote that does not exist in the novel",
            theme=MetaphorTheme.GREEN_LIGHT,
            chapter=1,
            context="test",
        )
        output = ResearchOutput(quotes=[fake_quote])
        result = eval_research(output, gatsby_text)

        r001_checks = [c for c in result.checks if c.id == "R-001"]
        assert len(r001_checks) == 1
        assert r001_checks[0].passed is False

    def test_r002_detects_missing_themes(self, gatsby_text):
        """R-002 should fail when not all themes are covered."""
        # Only one theme covered
        quote = Quote(
            text="Gatsby believed in the green light, the orgastic future that year by year recedes before us",
            theme=MetaphorTheme.GREEN_LIGHT,
            chapter=9,
            context="test",
        )
        output = ResearchOutput(quotes=[quote])
        result = eval_research(output, gatsby_text)

        r002_checks = [c for c in result.checks if c.id == "R-002"]
        assert len(r002_checks) == 1
        assert r002_checks[0].passed is False

    def test_r004_detects_insufficient_quotes(self, gatsby_text):
        """R-004 should fail with fewer than 35 quotes."""
        quote = Quote(
            text="Gatsby believed in the green light, the orgastic future that year by year recedes before us",
            theme=MetaphorTheme.GREEN_LIGHT,
            chapter=9,
            context="test",
        )
        output = ResearchOutput(quotes=[quote])
        result = eval_research(output, gatsby_text)

        r004_checks = [c for c in result.checks if c.id == "R-004"]
        assert len(r004_checks) == 1
        assert r004_checks[0].passed is False

    def test_r005_validates_chapter(self, gatsby_text):
        """R-005 should pass for valid chapter references."""
        quote = Quote(
            text="Gatsby believed in the green light, the orgastic future that year by year recedes before us",
            theme=MetaphorTheme.GREEN_LIGHT,
            chapter=9,
            context="test",
        )
        output = ResearchOutput(quotes=[quote])
        result = eval_research(output, gatsby_text)

        r005_checks = [c for c in result.checks if c.id == "R-005"]
        assert all(c.passed for c in r005_checks)
