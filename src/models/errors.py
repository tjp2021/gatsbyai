"""Error types for GatsbyAI pipeline."""


class GatsbyAIError(Exception):
    """Base error for all GatsbyAI errors."""

    pass


class AgentError(GatsbyAIError):
    """Agent failed after max retries."""

    def __init__(self, agent_name: str, attempts: int, last_error: str):
        self.agent_name = agent_name
        self.attempts = attempts
        self.last_error = last_error
        super().__init__(f"{agent_name} failed after {attempts} attempts: {last_error}")


class EvalError(GatsbyAIError):
    """Eval itself failed (API error, not content failure)."""

    def __init__(self, eval_name: str, reason: str):
        self.eval_name = eval_name
        self.reason = reason
        super().__init__(f"Eval {eval_name} error: {reason}")


class APIError(GatsbyAIError):
    """External service failed."""

    def __init__(
        self, service: str, status_code: int | None, message: str, retryable: bool
    ):
        self.service = service
        self.status_code = status_code
        self.message = message
        self.retryable = retryable
        super().__init__(f"{service} error ({status_code}): {message}")
