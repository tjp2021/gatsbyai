"""Research agent: extracts and verifies quotes from The Great Gatsby."""

import logging

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.config import RESEARCH_MAX_TOKENS
from src.models.enums import MetaphorTheme
from src.models.eval_types import RetryFeedback
from src.models.research import Quote, ResearchOutput, TargetedSearchRequest
from src.services.claude import ClaudeClient
from src.services.tracing import LangfuseTracer
from src.utils.text import normalize_for_matching

logger = logging.getLogger(__name__)


# --- Pydantic schemas for Claude tool_use responses ---


class QuoteSchema(BaseModel):
    """Schema for a single quote in Claude's tool_use response."""

    text: str = Field(description="Exact quote text from the novel")
    theme: str = Field(description="One of the 7 metaphor themes")
    chapter: int = Field(description="Chapter number 1-9")
    context: str = Field(description="Brief context for where this quote appears")


class ResearchOutputSchema(BaseModel):
    """Schema for the research agent's full output."""

    quotes: list[QuoteSchema] = Field(description="List of extracted quotes")


class TargetedSearchOutputSchema(BaseModel):
    """Schema for targeted search results."""

    quotes: list[QuoteSchema] = Field(description="Additional quotes for weak themes")


class ResearchAgent(BaseAgent):
    """Extracts quotes from The Great Gatsby organized by metaphor theme.

    The agent reads the full text and identifies quotes relevant to each of
    the 7 metaphor themes. After extraction, it locally verifies every quote
    against the source text and drops any that aren't verbatim matches.
    """

    def __init__(self, claude: ClaudeClient, langfuse: LangfuseTracer) -> None:
        super().__init__(claude, langfuse)

    async def run(
        self,
        gatsby_text: str,
        feedback: list[RetryFeedback] | None = None,
    ) -> ResearchOutput:
        """Extract quotes from the Gatsby text.

        Args:
            gatsby_text: Full text of The Great Gatsby.
            feedback: Optional retry feedback from failed eval checks.

        Returns:
            ResearchOutput with categorized, verified quotes only.
        """
        prompt = self._load_prompt("research/extract_quotes.txt")
        feedback_str = self._format_feedback(feedback)

        full_prompt = f"{prompt}\n\n--- SOURCE TEXT ---\n{gatsby_text}\n{feedback_str}"

        with self.langfuse.span("research_agent_call"):
            response = await self.claude.call_with_schema(
                prompt=full_prompt,
                output_schema=ResearchOutputSchema,
                tool_name="extract_quotes",
                max_tokens=RESEARCH_MAX_TOKENS,
            )

        # Convert Pydantic models to dataclasses
        raw_quotes = []
        for q in response.quotes:
            try:
                theme = MetaphorTheme(q.theme)
            except ValueError:
                logger.warning(f"Unknown theme '{q.theme}' for quote, skipping")
                continue
            raw_quotes.append(
                Quote(
                    text=q.text,
                    theme=theme,
                    chapter=q.chapter,
                    context=q.context,
                )
            )

        # Verify each quote against source text locally — drop unverified
        verified = self._verify_quotes(raw_quotes, gatsby_text)
        dropped = len(raw_quotes) - len(verified)
        if dropped:
            logger.info(
                f"Research: {len(verified)}/{len(raw_quotes)} quotes verified, "
                f"{dropped} dropped as not verbatim"
            )

        return ResearchOutput(quotes=verified)

    async def targeted_search(
        self,
        gatsby_text: str,
        request: TargetedSearchRequest,
    ) -> ResearchOutput:
        """Search for additional quotes on specific themes.

        Args:
            gatsby_text: Full text of The Great Gatsby.
            request: Specifies which themes need more quotes.

        Returns:
            ResearchOutput with additional verified quotes.
        """
        prompt = self._load_prompt("research/targeted_search.txt")

        existing_texts = [q.text[:80] for q in request.existing_quotes]
        themes_str = ", ".join(t.value for t in request.themes)

        full_prompt = (
            f"{prompt}\n\n"
            f"Themes needing more quotes: {themes_str}\n"
            f"Minimum additional quotes per theme: {request.min_additional_per_theme}\n\n"
            f"Quotes you have already found (DO NOT repeat these):\n"
            f"{chr(10).join(f'- {t}' for t in existing_texts)}\n\n"
            f"--- SOURCE TEXT ---\n{gatsby_text}"
        )

        with self.langfuse.span("targeted_search_call"):
            response = await self.claude.call_with_schema(
                prompt=full_prompt,
                output_schema=TargetedSearchOutputSchema,
                tool_name="targeted_search",
                max_tokens=RESEARCH_MAX_TOKENS,
            )

        raw_quotes = []
        for q in response.quotes:
            try:
                theme = MetaphorTheme(q.theme)
            except ValueError:
                logger.warning(f"Unknown theme '{q.theme}' in targeted search, skipping")
                continue
            raw_quotes.append(
                Quote(
                    text=q.text,
                    theme=theme,
                    chapter=q.chapter,
                    context=q.context,
                )
            )

        verified = self._verify_quotes(raw_quotes, gatsby_text)
        dropped = len(raw_quotes) - len(verified)
        if dropped:
            logger.info(
                f"Targeted search: {len(verified)}/{len(raw_quotes)} quotes verified, "
                f"{dropped} dropped"
            )

        return ResearchOutput(quotes=verified)

    @staticmethod
    def _verify_quotes(quotes: list[Quote], source_text: str) -> list[Quote]:
        """Verify quotes against source text. Returns only exact matches.

        No fuzzy matching — the eval checks exact substring match,
        so we must only pass through quotes that match exactly.
        """
        normalized_source = normalize_for_matching(source_text)
        verified = []
        for q in quotes:
            normalized_quote = normalize_for_matching(q.text)
            if normalized_quote in normalized_source:
                verified.append(q)
            else:
                logger.debug(f"Dropped unverified quote: '{q.text[:60]}...'")
        return verified
