"""Self-critique agent data models."""

from dataclasses import dataclass, field


@dataclass
class CritiqueIssue:
    """A single issue identified during self-critique."""

    location: str  # e.g., "introduction", "body_2", "conclusion"
    issue: str
    suggestion: str
    critical: bool = True


@dataclass
class CritiqueOutput:
    """Output from the self-critique agent."""

    overall_assessment: str  # "ready" or "needs_revision"
    critical_issues: list[CritiqueIssue] = field(default_factory=list)
    minor_issues: list[CritiqueIssue] = field(default_factory=list)

    @property
    def needs_revision(self) -> bool:
        return self.overall_assessment == "needs_revision"

    @property
    def all_issues(self) -> list[CritiqueIssue]:
        return self.critical_issues + self.minor_issues

    @property
    def issue_count(self) -> int:
        return len(self.all_issues)
