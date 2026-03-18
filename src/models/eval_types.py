"""Evaluation data models."""

from dataclasses import dataclass, field

from src.models.enums import MetaphorTheme


@dataclass
class Check:
    """A single evaluation check result."""

    id: str
    name: str
    passed: bool
    critical: bool
    reasoning: str
    suggestion: str = ""


@dataclass
class EvalResult:
    """Aggregated result of all checks for an eval."""

    checks: list[Check] = field(default_factory=list)
    weak_themes: list[MetaphorTheme] = field(default_factory=list)

    @property
    def all_passed(self) -> bool:
        return all(c.passed for c in self.checks)

    @property
    def all_critical_passed(self) -> bool:
        return all(c.passed for c in self.checks if c.critical)

    @property
    def failed_checks(self) -> list[Check]:
        return [c for c in self.checks if not c.passed]

    @property
    def failed_critical_checks(self) -> list[Check]:
        return [c for c in self.checks if c.critical and not c.passed]

    @property
    def warnings(self) -> list[Check]:
        return [c for c in self.checks if not c.critical and not c.passed]

    @property
    def passed_count(self) -> int:
        return sum(1 for c in self.checks if c.passed)

    @property
    def total_count(self) -> int:
        return len(self.checks)

    @property
    def summary(self) -> str:
        return (
            f"{self.passed_count}/{self.total_count} passed, "
            f"{len(self.failed_critical_checks)} critical failures, "
            f"{len(self.warnings)} warnings"
        )

    @property
    def detailed_summary(self) -> str:
        """Full summary with each check listed."""
        lines = [self.summary]
        for c in self.checks:
            status = "PASS" if c.passed else ("FAIL*" if c.critical else "WARN")
            lines.append(f"  [{status}] {c.id} {c.name}: {c.reasoning}")
        return "\n".join(lines)


@dataclass
class RetryFeedback:
    """Feedback from a failed eval check, used to guide agent retry."""

    check_id: str
    check_name: str
    reason: str
    suggestion: str
