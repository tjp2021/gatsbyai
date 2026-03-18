"""Self-critique agent: reviews essays before external evaluation."""

import logging

from pydantic import BaseModel, Field

from src.agents.base import BaseAgent
from src.config import ESCALATION_MODEL
from src.models.critique import CritiqueIssue, CritiqueOutput
from src.models.eval_types import RetryFeedback
from src.models.writing import WritingOutput
from src.services.claude import ClaudeClient
from src.services.tracing import LangfuseTracer

logger = logging.getLogger(__name__)


# --- Pydantic schema for Claude tool_use response ---


class CritiqueIssueSchema(BaseModel):
    """Schema for a single critique issue."""

    location: str = Field(description="Section where issue is found")
    issue: str = Field(description="Description of the issue")
    suggestion: str = Field(description="How to fix the issue")


class CritiqueOutputSchema(BaseModel):
    """Schema for the critique agent's output."""

    overall_assessment: str = Field(
        description="'ready' or 'needs_revision'"
    )
    critical_issues: list[CritiqueIssueSchema] = Field(
        default_factory=list,
        description="Issues that must be fixed",
    )
    minor_issues: list[CritiqueIssueSchema] = Field(
        default_factory=list,
        description="Issues that should be fixed if possible",
    )


class SelfCritiqueAgent(BaseAgent):
    """Reviews the essay before external evaluation, catching issues early.

    Uses the escalation model for more thorough analysis.
    Max 2 internal cycles before passing to writing eval.
    """

    def __init__(self, claude: ClaudeClient, langfuse: LangfuseTracer) -> None:
        super().__init__(claude, langfuse)

    async def run(
        self,
        writing: WritingOutput,
        feedback: list[RetryFeedback] | None = None,
    ) -> CritiqueOutput:
        """Critique the essay and identify issues.

        Args:
            writing: The complete writing output to critique.
            feedback: Optional retry feedback.

        Returns:
            CritiqueOutput with assessment and identified issues.
        """
        prompt = self._load_prompt("critique/self_critique.txt")
        feedback_str = self._format_feedback(feedback)

        full_prompt = (
            f"{prompt}\n\n"
            f"--- ESSAY TO REVIEW ---\n"
            f"Thesis: {writing.thesis}\n\n"
            f"{writing.essay_text}\n\n"
            f"--- SUMMARY ---\n{writing.summary}\n"
            f"{feedback_str}"
        )

        with self.langfuse.span("self_critique_agent_call"):
            response = await self.claude.call_with_schema(
                prompt=full_prompt,
                output_schema=CritiqueOutputSchema,
                tool_name="self_critique",
                model=ESCALATION_MODEL,
            )

        critical_issues = [
            CritiqueIssue(
                location=i.location,
                issue=i.issue,
                suggestion=i.suggestion,
                critical=True,
            )
            for i in response.critical_issues
        ]

        minor_issues = [
            CritiqueIssue(
                location=i.location,
                issue=i.issue,
                suggestion=i.suggestion,
                critical=False,
            )
            for i in response.minor_issues
        ]

        return CritiqueOutput(
            overall_assessment=response.overall_assessment,
            critical_issues=critical_issues,
            minor_issues=minor_issues,
        )
