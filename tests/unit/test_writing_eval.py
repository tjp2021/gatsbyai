"""Unit tests for writing evaluation."""

import pytest

from src.evals.writing_eval import eval_writing
from src.models.research import ResearchOutput
from src.models.writing import WritingOutput


class TestWritingEval:
    def test_word_count_check(self, gatsby_text, sample_research_output):
        """W-001: Essay word count must be 2500-3500."""
        output = WritingOutput(
            essay_text="word " * 2700,
            summary="summary " * 200,
            thesis="Fitzgerald argues demonstrates reveals the American Dream.",
        )
        result = eval_writing(output, sample_research_output, gatsby_text)
        w001 = [c for c in result.checks if c.id == "W-001"]
        assert w001[0].passed is True

    def test_short_essay_fails(self, gatsby_text, sample_research_output):
        """W-001: Short essay fails."""
        output = WritingOutput(
            essay_text="short essay",
            summary="short summary",
            thesis="test",
        )
        result = eval_writing(output, sample_research_output, gatsby_text)
        w001 = [c for c in result.checks if c.id == "W-001"]
        assert w001[0].passed is False

    def test_citation_count(self, gatsby_text, sample_research_output):
        """W-004: Needs 10+ citations."""
        citations = " ".join(f"(Fitzgerald, ch. {i % 9 + 1})" for i in range(12))
        output = WritingOutput(
            essay_text=f"The essay discusses {citations} throughout.",
            summary="summary",
            thesis="test",
        )
        result = eval_writing(output, sample_research_output, gatsby_text)
        w004 = [c for c in result.checks if c.id == "W-004"]
        assert w004[0].passed is True
