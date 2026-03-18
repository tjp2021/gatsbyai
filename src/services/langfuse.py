"""Langfuse observability wrapper with context manager pattern."""

import logging
import time
from contextlib import contextmanager
from typing import Any, Generator

from src.config import LANGFUSE_ENABLED, LANGFUSE_HOST, LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY

logger = logging.getLogger(__name__)


class LangfuseTracer:
    """Wrapper for Langfuse with context manager pattern.

    If Langfuse credentials are not configured, all operations are no-ops
    and the pipeline continues without tracing.
    """

    def __init__(self) -> None:
        self._client: Any = None
        self._current_trace: Any = None
        self._span_stack: list[Any] = []

        if LANGFUSE_ENABLED:
            try:
                from langfuse import Langfuse

                self._client = Langfuse(
                    public_key=LANGFUSE_PUBLIC_KEY,
                    secret_key=LANGFUSE_SECRET_KEY,
                    host=LANGFUSE_HOST,
                )
                logger.info("Langfuse tracing enabled")
            except ImportError:
                logger.warning("langfuse package not installed; tracing disabled")
            except Exception as e:
                logger.warning(f"Failed to initialize Langfuse: {e}; tracing disabled")
        else:
            logger.info("Langfuse credentials not configured; tracing disabled")

    @property
    def enabled(self) -> bool:
        return self._client is not None

    @contextmanager
    def trace(
        self, name: str, metadata: dict[str, Any] | None = None
    ) -> Generator[None, None, None]:
        """Start a new trace (top-level).

        Usage:
            with langfuse.trace("gatsby_analysis"):
                ...
        """
        if not self.enabled:
            yield
            return

        try:
            self._current_trace = self._client.trace(
                name=name,
                metadata=metadata or {},
            )
            yield
        except Exception as e:
            logger.warning(f"Langfuse trace error: {e}")
            yield
        finally:
            self._flush()

    @contextmanager
    def span(
        self, name: str, metadata: dict[str, Any] | None = None
    ) -> Generator[None, None, None]:
        """Create a span under current trace or parent span.

        Usage:
            with langfuse.span("research_phase"):
                ...
        """
        if not self.enabled or self._current_trace is None:
            yield
            return

        start_time = time.time()
        span = None

        try:
            parent = self._span_stack[-1] if self._span_stack else self._current_trace
            span = parent.span(name=name, metadata=metadata or {})
            self._span_stack.append(span)
            yield
        except Exception as e:
            if span is not None:
                span.end(metadata={"error": str(e)})
            logger.warning(f"Langfuse span error in '{name}': {e}")
            yield
        finally:
            elapsed_ms = (time.time() - start_time) * 1000
            if span is not None:
                span.end(metadata={"duration_ms": round(elapsed_ms, 2)})
            if self._span_stack and self._span_stack[-1] is span:
                self._span_stack.pop()

    def event(self, name: str, data: dict[str, Any] | None = None) -> None:
        """Log a discrete event under the current span or trace.

        Args:
            name: Event name (e.g., "R-001_check").
            data: Event data payload.
        """
        if not self.enabled:
            return

        try:
            parent = self._span_stack[-1] if self._span_stack else self._current_trace
            if parent is not None:
                parent.event(name=name, metadata=data or {})
        except Exception as e:
            logger.warning(f"Langfuse event error: {e}")

    def _flush(self) -> None:
        """Flush pending events to Langfuse."""
        if self._client is not None:
            try:
                self._client.flush()
            except Exception as e:
                logger.warning(f"Langfuse flush error: {e}")
