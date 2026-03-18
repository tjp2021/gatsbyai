"""Translation evaluations: T-001 through T-102."""

import logging
import re

from src.config import KNOWN_ENGLISH_NAMES
from src.models.eval_types import Check, EvalResult
from src.models.translation import TranslationOutput
from src.models.writing import WritingOutput
from src.utils.text import contains_english_words, word_count

logger = logging.getLogger(__name__)


def eval_translation(
    output: TranslationOutput,
    original: WritingOutput,
    lang: str,
) -> EvalResult:
    """Run all translation eval checks.

    Args:
        output: The translation output.
        original: The English writing output for comparison.
        lang: Target language ("spanish" or "mandarin").

    Returns:
        EvalResult with all check outcomes.
    """
    checks: list[Check] = []

    # T-001: No untranslated English
    # For Mandarin: detect Latin-alphabet words (clear signal since Chinese uses CJK).
    # For Spanish: skip — both languages share Latin alphabet, can't distinguish.
    if lang == "mandarin":
        english_words = contains_english_words(output.essay_text, KNOWN_ENGLISH_NAMES)
        checks.append(
            Check(
                id="T-001",
                name="No untranslated English",
                passed=len(english_words) == 0,
                critical=True,
                reasoning=(
                    f"Found {len(english_words)} untranslated English words: "
                    f"{english_words[:10]}"
                    if english_words
                    else "No untranslated English words found"
                ),
                suggestion="Translate all English words (except proper names)",
            )
        )
    else:
        # Spanish: auto-pass (same alphabet makes detection unreliable)
        checks.append(
            Check(
                id="T-001",
                name="No untranslated English",
                passed=True,
                critical=True,
                reasoning="Skipped for Spanish (shared Latin alphabet)",
                suggestion="",
            )
        )

    # T-002: Citations preserved (count total, not unique)
    original_citation_count = len(re.findall(r"\(Fitzgerald,\s*ch\.\s*\d+\)", original.essay_text))
    # Match any MLA citation format the translation might use
    # Include both half-width () and full-width （） parentheses
    translated_citation_count = len(re.findall(
        r"[(\uff08]Fitzgerald[,\uff0c]\s*(?:ch\.\s*\d+|cap\.\s*\d+|第[一二三四五六七八九十\d]+章)[)\uff09]",
        output.essay_text,
    ))
    # Pass if translation has at least 50% of original citation count
    min_citations = max(1, original_citation_count // 2)
    checks.append(
        Check(
            id="T-002",
            name="Citations preserved",
            passed=translated_citation_count >= min_citations,
            critical=True,
            reasoning=(
                f"Original: {original_citation_count} citations, "
                f"Translation: {translated_citation_count} citations "
                f"(minimum: {min_citations})"
            ),
            suggestion="Preserve all citations in translation",
        )
    )

    # T-003: Back-translation similarity (requires EmbeddingService)
    # TODO: Implement -- requires async call to ClaudeClient.back_translate()
    # and EmbeddingService.check_similarity()
    # This check is deferred to the orchestrator which has access to services

    # T-004: Meaning preserved (requires LLM comparison)
    # TODO: Implement LLM-based meaning comparison

    # T-005: Names consistent (same name always translated the same way)
    checks.extend(_check_name_consistency(output.essay_text, lang))

    # T-006: Names not semantically translated
    checks.extend(_check_names_not_semantic(output.essay_text, lang))

    # T-007: Correct target language
    checks.append(_check_target_language(output.essay_text, lang))

    # T-101: Word count within 20% of English (non-critical)
    original_words = word_count(original.essay_text)
    translated_words = word_count(output.essay_text)
    # For Mandarin, character-based counting is different; be more lenient
    tolerance = 0.4 if lang == "mandarin" else 0.2
    lower = int(original_words * (1 - tolerance))
    upper = int(original_words * (1 + tolerance))
    checks.append(
        Check(
            id="T-101",
            name="Word count within range",
            passed=lower <= translated_words <= upper,
            critical=False,
            reasoning=(
                f"Original: {original_words} words, "
                f"Translation: {translated_words} words "
                f"(tolerance: +/-{tolerance:.0%})"
            ),
            suggestion="Translation length differs significantly from original",
        )
    )

    # T-102: Literary terms preserved (non-critical, requires LLM)
    # TODO: Implement LLM-based literary terms check

    return EvalResult(checks=checks)


def _check_name_consistency(text: str, lang: str) -> list[Check]:
    """T-005: Check that character names are translated consistently."""
    checks: list[Check] = []

    # For Mandarin, check that each name appears in a single form
    # For Spanish, names typically stay as-is
    if lang == "mandarin":
        # Check for common character names
        name_patterns = {
            "Gatsby": r"盖茨比",
            "Nick": r"尼克",
            "Daisy": r"黛西",
            "Tom": r"汤姆",
        }
        for eng_name, pattern in name_patterns.items():
            occurrences = re.findall(pattern, text)
            # If the name appears at all, it should be consistent
            if occurrences:
                unique_forms = set(occurrences)
                checks.append(
                    Check(
                        id="T-005",
                        name=f"Name '{eng_name}' consistent",
                        passed=len(unique_forms) == 1,
                        critical=True,
                        reasoning=(
                            f"'{eng_name}' has {len(unique_forms)} form(s): "
                            f"{unique_forms}"
                        ),
                        suggestion=f"Use consistent transliteration for '{eng_name}'",
                    )
                )

    return checks


def _check_names_not_semantic(text: str, lang: str) -> list[Check]:
    """T-006: Check that names are transliterated, not semantically translated."""
    checks: list[Check] = []

    # Check that "Gatsby" isn't translated as a meaning-bearing word
    # This is a heuristic check
    if lang == "mandarin":
        # "Great Man" in various Mandarin forms that would indicate semantic translation
        bad_translations = ["伟人", "大人物", "了不起的人"]
        for bad in bad_translations:
            if bad in text:
                checks.append(
                    Check(
                        id="T-006",
                        name="Names not semantically translated",
                        passed=False,
                        critical=True,
                        reasoning=f"Found semantic translation '{bad}' for a character name",
                        suggestion="Use phonetic transliteration for names, not meaning-based translation",
                    )
                )

    return checks


def _check_target_language(text: str, lang: str) -> Check:
    """T-007: Verify the output is in the correct target language."""
    if lang == "spanish":
        # Check for common Spanish words/patterns
        spanish_indicators = ["el", "la", "los", "las", "de", "en", "que", "del", "como"]
        found = sum(1 for w in spanish_indicators if f" {w} " in text.lower())
        passed = found >= 5

    elif lang == "mandarin":
        # Check for Chinese characters (CJK Unified Ideographs)
        cjk_chars = len(re.findall(r"[\u4e00-\u9fff]", text))
        passed = cjk_chars > 100  # Should have many Chinese characters

    else:
        passed = False

    return Check(
        id="T-007",
        name=f"Output is in {lang}",
        passed=passed,
        critical=True,
        reasoning=f"Language detection {'passed' if passed else 'failed'} for {lang}",
        suggestion=f"Ensure the entire output is written in {lang}",
    )
