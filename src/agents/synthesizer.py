"""Synthesizer agent: combines sections into a complete essay."""

import logging

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.config import RESEARCH_MAX_TOKENS
from src.models.critique import CritiqueOutput
from src.models.eval_types import RetryFeedback
from src.models.planning import EssayPlan
from src.models.writing import SectionOutput, WritingOutput
from src.services.claude import ClaudeClient
from src.services.tracing import LangfuseTracer
from src.utils.text import word_count

logger = logging.getLogger(__name__)


# --- Pydantic schema for Claude tool_use response ---


class WritingOutputSchema(BaseModel):
    """Schema for the synthesizer's output."""

    essay_text: str = Field(description="The complete essay text")
    summary: str = Field(description="200-word summary of the essay")


class SynthesizerAgent(BaseAgent):
    """Combines individual sections into a coherent, complete essay.

    Handles both initial synthesis and revision after self-critique.
    If CritiqueOutput is provided, builds a revision prompt that
    addresses the identified issues.
    """

    def __init__(self, claude: ClaudeClient, langfuse: LangfuseTracer) -> None:
        super().__init__(claude, langfuse)

    async def run(
        self,
        sections: list[SectionOutput],
        plan: EssayPlan,
        critique: CritiqueOutput | None = None,
        feedback: list[RetryFeedback] | None = None,
    ) -> WritingOutput:
        """Synthesize sections into a complete essay.

        Args:
            sections: The written sections to combine.
            plan: The essay plan for reference.
            critique: Optional critique output for revision.
            feedback: Optional retry feedback from eval.

        Returns:
            WritingOutput with complete essay and summary.
        """
        if critique and critique.needs_revision:
            prompt = self._build_revision_prompt(sections, plan, critique)
        else:
            prompt = self._build_synthesis_prompt(sections, plan)

        feedback_str = self._format_feedback(feedback)
        full_prompt = f"{prompt}\n{feedback_str}"

        with self.langfuse.span("synthesizer_agent_call"):
            response = await self.claude.call_with_schema(
                prompt=full_prompt,
                output_schema=WritingOutputSchema,
                tool_name="synthesize_essay",
                max_tokens=RESEARCH_MAX_TOKENS,  # Need room for full essay + summary
            )

        return WritingOutput(
            essay_text=response.essay_text,
            summary=response.summary,
            thesis=plan.thesis,
            sections=sections,
        )

    def _build_synthesis_prompt(
        self, sections: list[SectionOutput], plan: EssayPlan
    ) -> str:
        """Build the initial synthesis prompt."""
        synth_prompt = self._load_prompt("writing/synthesize.txt")
        summary_prompt = self._load_prompt("writing/generate_summary.txt")

        sections_text = "\n\n".join(
            f"### {s.title}\n{s.content}" for s in sections
        )

        return (
            f"{synth_prompt}\n\n"
            f"--- THESIS ---\n{plan.thesis}\n\n"
            f"--- SECTIONS TO SYNTHESIZE ---\n{sections_text}\n\n"
            f"--- SUMMARY INSTRUCTIONS ---\n{summary_prompt}"
        )

    def _build_revision_prompt(
        self,
        sections: list[SectionOutput],
        plan: EssayPlan,
        critique: CritiqueOutput,
    ) -> str:
        """Build a revision prompt incorporating critique feedback."""
        synth_prompt = self._load_prompt("writing/synthesize.txt")
        summary_prompt = self._load_prompt("writing/generate_summary.txt")

        sections_text = "\n\n".join(
            f"### {s.title}\n{s.content}" for s in sections
        )

        critique_text = self._format_critique(critique)

        return (
            f"{synth_prompt}\n\n"
            f"--- THESIS ---\n{plan.thesis}\n\n"
            f"--- SECTIONS TO REVISE ---\n{sections_text}\n\n"
            f"--- CRITIQUE (address ALL issues below) ---\n{critique_text}\n\n"
            f"--- SUMMARY INSTRUCTIONS ---\n{summary_prompt}"
        )

    def _format_critique(self, critique: CritiqueOutput) -> str:
        """Format critique issues for prompt injection."""
        lines = []
        if critique.critical_issues:
            lines.append("CRITICAL ISSUES (must fix):")
            for issue in critique.critical_issues:
                lines.append(f"  - [{issue.location}] {issue.issue}")
                lines.append(f"    Suggestion: {issue.suggestion}")

        if critique.minor_issues:
            lines.append("\nMINOR ISSUES (fix if possible):")
            for issue in critique.minor_issues:
                lines.append(f"  - [{issue.location}] {issue.issue}")
                lines.append(f"    Suggestion: {issue.suggestion}")

        return "\n".join(lines)
