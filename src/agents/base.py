"""Base agent class for all GatsbyAI agents."""

import logging
from abc import ABC, abstractmethod
from typing import Any

from src.models.eval_types import RetryFeedback
from src.services.claude import ClaudeClient
from src.services.tracing import LangfuseTracer
from src.utils.io import load_prompt

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base class for all agents.

    Provides:
    - Claude client and Langfuse tracer via dependency injection
    - Prompt loading from prompts/ directory
    - Retry feedback formatting
    """

    def __init__(self, claude: ClaudeClient, langfuse: LangfuseTracer) -> None:
        self.claude = claude
        self.langfuse = langfuse

    @abstractmethod
    async def run(self, *args: Any, feedback: list[RetryFeedback] | None = None) -> Any:
        """Execute agent. Subclasses implement.

        Args:
            *args: Agent-specific inputs.
            feedback: Optional retry feedback from failed eval checks.

        Returns:
            Agent-specific output dataclass.
        """
        ...

    def _load_prompt(self, filename: str) -> str:
        """Load prompt template from prompts/ directory.

        Args:
            filename: Relative path within prompts/ (e.g., "research/extract_quotes.txt").

        Returns:
            The prompt template string.
        """
        return load_prompt(filename)

    def _format_feedback(self, feedback: list[RetryFeedback] | None) -> str:
        """Format retry feedback for injection into prompt.

        Args:
            feedback: List of feedback items from failed checks.

        Returns:
            Formatted feedback string, or empty string if no feedback.
        """
        if not feedback:
            return ""

        lines = [
            "",
            "=" * 60,
            "IMPORTANT: Your previous attempt failed these checks.",
            "You MUST fix them in this attempt:",
            "=" * 60,
        ]
        for fb in feedback:
            lines.append("")
            lines.append(f"[{fb.check_id}] {fb.check_name}")
            lines.append(f"  Problem: {fb.reason}")
            lines.append(f"  Required fix: {fb.suggestion}")

        lines.append("")
        lines.append("=" * 60)
        return "\n".join(lines)
