"""Section writer agent: writes individual essay sections."""

import logging
import re

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.models.eval_types import RetryFeedback
from src.models.planning import SectionPlan
from src.models.writing import SectionOutput
from src.services.claude import ClaudeClient
from src.services.tracing import LangfuseTracer
from src.utils.text import normalize_for_matching

logger = logging.getLogger(__name__)


# --- Pydantic schema for Claude tool_use response ---


class SectionOutputSchema(BaseModel):
    """Schema for a section writer's output."""

    content: str = Field(description="The written section content")
    title: str = Field(description="Section title as written")


class SectionWriterAgent(BaseAgent):
    """Writes individual sections of the essay.

    Single class, stateless. The same instance handles all sections.
    Differentiation comes from the SectionPlan input — introduction,
    body, and conclusion sections use different prompt templates.

    After writing, quotes in the output are repaired: any paraphrased
    quote is replaced with the exact assigned quote text.
    """

    def __init__(self, claude: ClaudeClient, langfuse: LangfuseTracer) -> None:
        super().__init__(claude, langfuse)

    async def run(
        self,
        plan: SectionPlan,
        feedback: list[RetryFeedback] | None = None,
    ) -> SectionOutput:
        """Write a single section based on its plan.

        Args:
            plan: The section plan with themes, quotes, and requirements.
            feedback: Optional retry feedback.

        Returns:
            SectionOutput with the written content (quotes repaired).
        """
        prompt_map = {
            "introduction": "writing/section_intro.txt",
            "body": "writing/section_body.txt",
            "conclusion": "writing/section_conclusion.txt",
        }
        prompt_file = prompt_map.get(plan.section_type, "writing/section_body.txt")
        prompt = self._load_prompt(prompt_file)
        feedback_str = self._format_feedback(feedback)

        quotes_text = "\n".join(
            f"- \"{q.text}\" (Chapter {q.chapter}) — {q.context}"
            for q in plan.assigned_quotes
        )
        themes_text = ", ".join(t.value for t in plan.themes)

        full_prompt = (
            f"{prompt}\n\n"
            f"--- SECTION DETAILS ---\n"
            f"Section: {plan.title}\n"
            f"Type: {plan.section_type}\n"
            f"Thesis: {plan.thesis}\n"
            f"Themes: {themes_text}\n"
            f"Word target: {plan.word_target} words (MUST be between "
            f"{int(plan.word_target * 0.8)} and {int(plan.word_target * 1.2)} words)\n"
            f"Requirements: {plan.requirements}\n\n"
            f"--- ASSIGNED QUOTES (you MUST use all of these EXACTLY as written) ---\n"
            f"{quotes_text}\n"
            f"{feedback_str}"
        )

        with self.langfuse.span(f"section_writer_{plan.section_id}"):
            response = await self.claude.call_with_schema(
                prompt=full_prompt,
                output_schema=SectionOutputSchema,
                tool_name="write_section",
            )

        # Repair paraphrased quotes: replace near-matches with exact assigned quotes
        repaired_content = self._repair_quotes(response.content, plan)

        return SectionOutput(
            section_id=plan.section_id,
            section_type=plan.section_type,
            title=response.title,
            content=repaired_content,
        )

    @staticmethod
    def _repair_quotes(content: str, plan: SectionPlan) -> str:
        """Replace paraphrased quotes with exact assigned quote text.

        For each quoted passage in the output, checks if it closely matches
        an assigned quote. If so, replaces it with the exact assigned text.
        """
        assigned_quotes = {
            normalize_for_matching(q.text): q.text
            for q in plan.assigned_quotes
        }

        # Find all quoted passages in the content
        def replace_quote(match: re.Match) -> str:
            quoted_text = match.group(1)
            normalized = normalize_for_matching(quoted_text)

            # Exact match — no repair needed
            if normalized in assigned_quotes:
                return f'"{assigned_quotes[normalized]}"'

            # Fuzzy match: check if first 8 words of any assigned quote match
            for norm_assigned, exact_assigned in assigned_quotes.items():
                assigned_words = norm_assigned.split()
                quoted_words = normalized.split()

                if len(assigned_words) >= 8 and len(quoted_words) >= 8:
                    if " ".join(assigned_words[:8]) == " ".join(quoted_words[:8]):
                        logger.info(
                            f"Repaired quote: '{quoted_text[:40]}...' → "
                            f"'{exact_assigned[:40]}...'"
                        )
                        return f'"{exact_assigned}"'

                # Also check if the quoted text is a substring of the assigned quote
                if len(normalized) > 20 and normalized in norm_assigned:
                    logger.info(
                        f"Repaired partial quote: '{quoted_text[:40]}...' → "
                        f"'{exact_assigned[:40]}...'"
                    )
                    return f'"{exact_assigned}"'

            # No match found — return unchanged
            return match.group(0)

        # Replace quoted passages (30+ chars to avoid short phrases)
        repaired = re.sub(r'"([^"]{30,})"', replace_quote, content)
        return repaired
