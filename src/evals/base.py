"""Base evaluation class and helpers."""

from src.models.eval_types import Check, EvalResult


class BaseEval:
    """Abstract base for evaluation modules.

    In practice, evals are implemented as module-level functions (pure functions
    with explicit parameters). This base class provides shared helper methods
    that eval functions can call.
    """

    @staticmethod
    def make_check(
        check_id: str,
        name: str,
        passed: bool,
        critical: bool,
        reasoning: str,
        suggestion: str = "",
    ) -> Check:
        """Create a Check instance. Convenience wrapper."""
        return Check(
            id=check_id,
            name=name,
            passed=passed,
            critical=critical,
            reasoning=reasoning,
            suggestion=suggestion,
        )

    @staticmethod
    def make_result(checks: list[Check]) -> EvalResult:
        """Create an EvalResult from a list of checks."""
        return EvalResult(checks=checks)
