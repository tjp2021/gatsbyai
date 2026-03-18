"""Planner agent: creates an essay plan from research output."""

import logging

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.models.enums import MetaphorTheme
from src.models.eval_types import RetryFeedback
from src.models.planning import EssayPlan, EssayRequirements, SectionPlan
from src.models.research import Quote, ResearchOutput
from src.services.claude import ClaudeClient
from src.services.tracing import LangfuseTracer

logger = logging.getLogger(__name__)


# --- Pydantic schemas for Claude tool_use responses ---


class SectionPlanSchema(BaseModel):
    """Schema for a section plan in Claude's response."""

    section_id: str = Field(description="Unique section identifier")
    section_type: str = Field(description="'introduction', 'body', or 'conclusion'")
    title: str = Field(description="Section title")
    themes: list[str] = Field(description="Theme values assigned to this section")
    quote_indices: list[int] = Field(
        description="Indices into the quotes list for assigned quotes"
    )
    word_target: int = Field(description="Target word count for this section")
    requirements: str = Field(description="Specific requirements for this section")


class EssayPlanSchema(BaseModel):
    """Schema for the full essay plan."""

    thesis: str = Field(description="The essay's thesis statement")
    sections: list[SectionPlanSchema] = Field(description="Ordered list of section plans")


class PlannerAgent(BaseAgent):
    """Creates an essay plan from research output.

    Takes the collected quotes and essay requirements, then produces
    a structured plan with sections, theme assignments, quote assignments,
    and word targets.
    """

    def __init__(self, claude: ClaudeClient, langfuse: LangfuseTracer) -> None:
        super().__init__(claude, langfuse)

    async def run(
        self,
        research: ResearchOutput,
        requirements: EssayRequirements,
        feedback: list[RetryFeedback] | None = None,
    ) -> EssayPlan:
        """Create an essay plan from research output.

        Args:
            research: The research output containing quotes.
            requirements: Essay constraints (word counts, etc.).
            feedback: Optional retry feedback.

        Returns:
            A complete EssayPlan.
        """
        prompt = self._load_prompt("planning/create_plan.txt")
        feedback_str = self._format_feedback(feedback)

        # Format quotes for the prompt
        quotes_text = self._format_quotes_for_prompt(research)
        requirements_text = self._format_requirements(requirements)

        full_prompt = (
            f"{prompt}\n\n"
            f"--- AVAILABLE QUOTES ---\n{quotes_text}\n\n"
            f"--- REQUIREMENTS ---\n{requirements_text}\n"
            f"{feedback_str}"
        )

        with self.langfuse.span("planner_agent_call"):
            response = await self.claude.call_with_schema(
                prompt=full_prompt,
                output_schema=EssayPlanSchema,
                tool_name="create_plan",
            )

        # Convert to dataclasses
        sections = []
        for sp in response.sections:
            themes = []
            for t in sp.themes:
                try:
                    themes.append(MetaphorTheme(t))
                except ValueError:
                    logger.warning(f"Unknown theme '{t}' in plan, skipping")

            assigned_quotes = []
            for idx in sp.quote_indices:
                if 0 <= idx < len(research.quotes):
                    assigned_quotes.append(research.quotes[idx])
                else:
                    logger.warning(f"Quote index {idx} out of range, skipping")

            sections.append(
                SectionPlan(
                    section_id=sp.section_id,
                    section_type=sp.section_type,
                    title=sp.title,
                    themes=themes,
                    assigned_quotes=assigned_quotes,
                    word_target=sp.word_target,
                    requirements=sp.requirements,
                    thesis=response.thesis,
                )
            )

        return EssayPlan(
            thesis=response.thesis,
            sections=sections,
            requirements=requirements,
        )

    def _format_quotes_for_prompt(self, research: ResearchOutput) -> str:
        """Format research quotes as numbered list for the prompt."""
        lines = []
        for i, q in enumerate(research.quotes):
            lines.append(
                f"[{i}] ({q.theme.value}, Ch.{q.chapter}) \"{q.text}\""
                f" — Context: {q.context}"
            )
        return "\n".join(lines)

    def _format_requirements(self, req: EssayRequirements) -> str:
        """Format essay requirements for the prompt."""
        return (
            f"Total word count: {req.total_word_min}-{req.total_word_max}\n"
            f"Page target: {req.page_target_min}-{req.page_target_max} pages\n"
            f"Summary: {req.summary_word_min}-{req.summary_word_max} words\n"
            f"Section defaults: {req.section_defaults}"
        )
