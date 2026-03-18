"""Unit tests for text utilities."""

import pytest

from src.utils.text import (
    contains_english_words,
    count_citations,
    estimate_page_count,
    extract_citations,
    extract_quotes_from_essay,
    normalize_for_matching,
    quote_exists_in_source,
    word_count,
)


class TestNormalizeForMatching:
    def test_smart_quotes_to_ascii(self):
        text = "\u201cHello\u201d"
        assert '"hello"' == normalize_for_matching(text)

    def test_smart_single_quotes(self):
        text = "\u2018it\u2019s\u2019"
        assert "'it's'" == normalize_for_matching(text)

    def test_em_dash(self):
        text = "word\u2014word"
        assert "word--word" == normalize_for_matching(text)

    def test_en_dash(self):
        text = "word\u2013word"
        assert "word-word" == normalize_for_matching(text)

    def test_ellipsis(self):
        text = "word\u2026"
        assert "word..." == normalize_for_matching(text)

    def test_whitespace_collapse(self):
        text = "  hello   world  \n  test  "
        assert "hello world test" == normalize_for_matching(text)

    def test_lowercase(self):
        text = "Hello WORLD"
        assert "hello world" == normalize_for_matching(text)

    def test_combined_normalization(self):
        text = '  \u201cGatsby  believed\u201d\u2014the  dream  '
        result = normalize_for_matching(text)
        assert '"gatsby believed"--the dream' == result


class TestQuoteExistsInSource:
    def test_exact_match(self, gatsby_text):
        assert quote_exists_in_source(
            "Gatsby believed in the green light", gatsby_text
        )

    def test_case_insensitive(self, gatsby_text):
        assert quote_exists_in_source(
            "GATSBY BELIEVED IN THE GREEN LIGHT", gatsby_text
        )

    def test_not_found(self, gatsby_text):
        assert not quote_exists_in_source(
            "This quote does not exist anywhere in the text", gatsby_text
        )

    def test_whitespace_tolerance(self, gatsby_text):
        # Should match even with different whitespace
        assert quote_exists_in_source(
            "Gatsby  believed  in  the  green  light", gatsby_text
        )


class TestWordCount:
    def test_simple(self):
        assert word_count("one two three") == 3

    def test_empty(self):
        assert word_count("") == 0

    def test_whitespace_only(self):
        assert word_count("   ") == 0

    def test_multiline(self):
        assert word_count("one\ntwo\nthree") == 3


class TestExtractQuotesFromEssay:
    def test_basic_extraction(self):
        text = 'As Fitzgerald writes, "the green light at the end of the dock" symbolizes hope.'
        quotes = extract_quotes_from_essay(text)
        assert len(quotes) == 1
        assert "the green light at the end of the dock" in quotes[0]

    def test_filters_short_quotes(self):
        text = 'The "American Dream" is central. "It was a long passage about many things" appears.'
        quotes = extract_quotes_from_essay(text)
        # "American Dream" is <5 words, should be filtered
        assert len(quotes) == 1

    def test_smart_quotes(self):
        text = '\u201cGatsby believed in the green light and the future\u201d is the key line.'
        quotes = extract_quotes_from_essay(text)
        assert len(quotes) == 1

    def test_no_quotes(self):
        text = "This paragraph has no quoted text at all."
        quotes = extract_quotes_from_essay(text)
        assert len(quotes) == 0


class TestExtractCitations:
    def test_basic(self):
        text = "As stated (Fitzgerald, ch. 3), the party symbolizes excess."
        citations = extract_citations(text)
        assert citations == ["ch. 3"]

    def test_multiple(self):
        text = "See (Fitzgerald, ch. 1) and (Fitzgerald, ch. 9) for evidence."
        citations = extract_citations(text)
        assert len(citations) == 2

    def test_no_citations(self):
        text = "This text has no citations."
        citations = extract_citations(text)
        assert len(citations) == 0


class TestCountCitations:
    def test_count(self):
        text = "(Fitzgerald, ch. 1) and (Fitzgerald, ch. 2) and (Fitzgerald, ch. 3)"
        assert count_citations(text) == 3


class TestEstimatePageCount:
    def test_standard(self):
        # 250 words = 1 page at standard settings
        assert estimate_page_count(250) == pytest.approx(1.0)

    def test_2500_words(self):
        # 2500 words = 10 pages
        assert estimate_page_count(2500) == pytest.approx(10.0)


class TestContainsEnglishWords:
    def test_finds_english_in_foreign_text(self):
        text = "Esta es una oracion con la palabra Fitzgerald y metaphor"
        names = {"Fitzgerald"}
        result = contains_english_words(text, names)
        assert "metaphor" in result
        assert "Fitzgerald" not in result

    def test_short_words_ignored(self):
        # Words <=5 chars are ignored
        text = "Corto short texto"
        result = contains_english_words(text)
        assert len(result) == 0

    def test_empty_text(self):
        result = contains_english_words("")
        assert len(result) == 0
