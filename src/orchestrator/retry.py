"""Retry logic with eval-based feedback loop."""

import asyncio
import logging
from typing import Any, Callable

from src.agents.base import BaseAgent
from src.models.errors import AgentError, APIError
from src.models.eval_types import EvalResult, RetryFeedback
from src.services.tracing import LangfuseTracer

logger = logging.getLogger(__name__)


async def run_with_retry(
    agent: BaseAgent,
    eval_fn: Callable[..., EvalResult],
    max_retries: int,
    langfuse: LangfuseTracer,
    agent_args: tuple = (),
    agent_kwargs: dict[str, Any] | None = None,
    eval_args: tuple = (),
    eval_kwargs: dict[str, Any] | None = None,
    return_best_on_failure: bool = False,
) -> tuple[Any, EvalResult]:
    """Run agent with eval-based retry loop.

    1. Call agent.run(*agent_args, **agent_kwargs)
    2. Evaluate output with eval_fn(output, *eval_args, **eval_kwargs)
    3. If critical checks fail and retries remain, build feedback and retry
    4. Return (output, eval_result) on success
    5. If return_best_on_failure, return last output even on failure
    6. Otherwise raise AgentError after max retries exhausted

    Args:
        agent: The agent to run.
        eval_fn: Evaluation function to assess output.
        max_retries: Maximum number of retry attempts.
        langfuse: Langfuse tracer for observability.
        agent_args: Positional args for agent.run().
        agent_kwargs: Keyword args for agent.run().
        eval_args: Additional positional args for eval_fn (after output).
        eval_kwargs: Additional keyword args for eval_fn.
        return_best_on_failure: If True, return last output even if evals fail.

    Returns:
        Tuple of (agent_output, eval_result).

    Raises:
        AgentError: If max retries exceeded (and return_best_on_failure=False).
    """
    if agent_kwargs is None:
        agent_kwargs = {}
    if eval_kwargs is None:
        eval_kwargs = {}

    feedback_history: list[RetryFeedback] = []
    last_output: Any = None
    last_eval_result: EvalResult | None = None

    for attempt in range(max_retries + 1):
        with langfuse.span(f"attempt_{attempt}", metadata={"attempt": attempt}):
            try:
                # Run agent with feedback if retrying
                kwargs = {**agent_kwargs}
                if feedback_history:
                    kwargs["feedback"] = feedback_history

                output = await agent.run(*agent_args, **kwargs)
                last_output = output

                # Evaluate
                eval_result = eval_fn(output, *eval_args, **eval_kwargs)
                last_eval_result = eval_result

                langfuse.event(
                    f"eval_attempt_{attempt}",
                    data={
                        "passed": eval_result.all_critical_passed,
                        "summary": eval_result.summary,
                    },
                )

                if eval_result.all_critical_passed:
                    logger.info(
                        f"{agent.__class__.__name__} passed on attempt {attempt + 1}"
                    )
                    return output, eval_result

                # Log detailed failures
                logger.warning(
                    f"{agent.__class__.__name__} failed attempt {attempt + 1}:\n"
                    f"{eval_result.detailed_summary}"
                )

                # Build feedback for next attempt
                for check in eval_result.failed_critical_checks:
                    feedback_history.append(
                        RetryFeedback(
                            check_id=check.id,
                            check_name=check.name,
                            reason=check.reasoning,
                            suggestion=check.suggestion,
                        )
                    )

            except APIError as e:
                if e.retryable and attempt < max_retries:
                    wait_time = min(2**attempt, 30)  # Exponential backoff, max 30s
                    logger.warning(
                        f"API error on attempt {attempt + 1}, "
                        f"retrying in {wait_time}s: {e}"
                    )
                    await asyncio.sleep(wait_time)
                    continue
                raise

    # Max retries exceeded
    if return_best_on_failure and last_output is not None and last_eval_result is not None:
        failed_checks = [c.id for c in last_eval_result.failed_critical_checks]
        logger.warning(
            f"{agent.__class__.__name__} returning best output after "
            f"{max_retries + 1} attempts (failed: {failed_checks})"
        )
        return last_output, last_eval_result

    failed_checks = (
        [c.id for c in last_eval_result.failed_critical_checks]
        if last_eval_result
        else ["unknown"]
    )
    raise AgentError(
        agent_name=agent.__class__.__name__,
        attempts=max_retries + 1,
        last_error=f"Failed checks: {failed_checks}",
    )
