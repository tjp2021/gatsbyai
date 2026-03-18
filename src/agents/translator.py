"""Translator agent: translates essays to Spanish and Mandarin."""

import logging

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.config import TRANSLATION_MAX_TOKENS
from src.models.eval_types import RetryFeedback
from src.models.translation import TranslationOutput
from src.models.writing import WritingOutput
from src.services.claude import ClaudeClient
from src.services.tracing import LangfuseTracer

logger = logging.getLogger(__name__)


# --- Pydantic schema for Claude tool_use response ---


class TranslationSchema(BaseModel):
    """Schema for translation output."""

    essay_text: str = Field(description="Translated essay text")
    summary: str = Field(description="Translated summary")


class TranslatorAgent(BaseAgent):
    """Translates essays to target languages (Spanish, Mandarin).

    Uses language-specific prompt templates. For Mandarin, includes
    character name transliteration guidance.
    """

    def __init__(self, claude: ClaudeClient, langfuse: LangfuseTracer) -> None:
        super().__init__(claude, langfuse)

    async def run(
        self,
        writing: WritingOutput,
        language: str,
        feedback: list[RetryFeedback] | None = None,
    ) -> TranslationOutput:
        """Translate the essay and summary to the target language.

        Args:
            writing: The English writing output to translate.
            language: Target language ("spanish" or "mandarin").
            feedback: Optional retry feedback.

        Returns:
            TranslationOutput with translated text.
        """
        prompt_map = {
            "spanish": "translation/translate_spanish.txt",
            "mandarin": "translation/translate_mandarin.txt",
        }
        prompt_file = prompt_map.get(language)
        if not prompt_file:
            raise ValueError(f"Unsupported translation language: {language}")

        prompt = self._load_prompt(prompt_file)
        feedback_str = self._format_feedback(feedback)

        # For Mandarin, load name map
        name_guidance = ""
        if language == "mandarin":
            name_guidance = self._load_mandarin_names()

        full_prompt = (
            f"{prompt}\n\n"
            f"{name_guidance}"
            f"--- ENGLISH ESSAY ---\n{writing.essay_text}\n\n"
            f"--- ENGLISH SUMMARY ---\n{writing.summary}\n"
            f"{feedback_str}"
        )

        with self.langfuse.span(f"translator_{language}_call"):
            response = await self.claude.call_with_schema(
                prompt=full_prompt,
                output_schema=TranslationSchema,
                tool_name=f"translate_{language}",
                max_tokens=TRANSLATION_MAX_TOKENS,
            )

        return TranslationOutput(
            essay_text=response.essay_text,
            summary=response.summary,
            language=language,
        )

    def _load_mandarin_names(self) -> str:
        """Load and format the Mandarin name transliteration map."""
        try:
            from src.utils.io import load_mandarin_names

            names = load_mandarin_names()
            lines = ["--- CHARACTER NAME TRANSLITERATIONS ---"]
            lines.append("Use these EXACT transliterations for character names:")
            for category, mapping in names.items():
                for eng, mandarin in mapping.items():
                    lines.append(f"  {eng} -> {mandarin}")
            lines.append("")
            return "\n".join(lines)
        except FileNotFoundError:
            logger.warning("Mandarin names file not found; proceeding without")
            return ""
