"""Unit tests for translation evaluation."""

import pytest

from src.evals.translation_eval import eval_translation
from src.models.translation import TranslationOutput
from src.models.writing import WritingOutput


class TestTranslationEval:
    def test_t001_no_english_words(self):
        """T-001: No untranslated English words."""
        original = WritingOutput(
            essay_text="The green light symbolizes hope (Fitzgerald, ch. 1).",
            summary="Summary text.",
            thesis="test",
        )
        translated = TranslationOutput(
            essay_text="La luz verde simboliza la esperanza (Fitzgerald, cap. 1). "
            "Gatsby es el nombre del personaje principal.",
            summary="Resumen del texto.",
            language="spanish",
        )
        result = eval_translation(translated, original, "spanish")
        t001 = [c for c in result.checks if c.id == "T-001"]
        assert len(t001) == 1

    def test_t002_citations_preserved(self):
        """T-002: Citations should be preserved."""
        original = WritingOutput(
            essay_text="As shown (Fitzgerald, ch. 1) and (Fitzgerald, ch. 3).",
            summary="Summary.",
            thesis="test",
        )
        translated = TranslationOutput(
            essay_text="Como se muestra (Fitzgerald, cap. 1) y (Fitzgerald, cap. 3).",
            summary="Resumen.",
            language="spanish",
        )
        result = eval_translation(translated, original, "spanish")
        t002 = [c for c in result.checks if c.id == "T-002"]
        assert t002[0].passed is True

    def test_t007_spanish_detected(self):
        """T-007: Spanish text should be detected as Spanish."""
        original = WritingOutput(
            essay_text="Test essay.",
            summary="Test summary.",
            thesis="test",
        )
        translated = TranslationOutput(
            essay_text=(
                "En la novela de Fitzgerald, el simbolismo es fundamental para "
                "la comprension del sueno americano. La luz verde que Gatsby "
                "observa desde el muelle de Daisy representa las aspiraciones "
                "inalcanzables que impulsan la narrativa del texto."
            ),
            summary="Resumen del analisis.",
            language="spanish",
        )
        result = eval_translation(translated, original, "spanish")
        t007 = [c for c in result.checks if c.id == "T-007"]
        assert t007[0].passed is True
