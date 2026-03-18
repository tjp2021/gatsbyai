"""OpenTelemetry tracing wrapper with context manager pattern.

Drop-in replacement for the former LangfuseTracer. Provides the same
interface: trace() and span() context managers, plus event().

Default: ConsoleSpanExporter (development).
Set OTEL_EXPORTER_OTLP_ENDPOINT for production OTLP export.
"""

import logging
import time
from contextlib import contextmanager
from typing import Any, Generator

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    ConsoleSpanExporter,
    SimpleSpanProcessor,
)

from src.config import OTEL_EXPORTER_OTLP_ENDPOINT, TRACING_ENABLED

logger = logging.getLogger(__name__)


def _build_tracer_provider() -> TracerProvider | None:
    """Build and configure the OTel tracer provider."""
    if not TRACING_ENABLED:
        return None

    provider = TracerProvider()

    if OTEL_EXPORTER_OTLP_ENDPOINT:
        try:
            from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import (
                OTLPSpanExporter,
            )

            otlp_exporter = OTLPSpanExporter(endpoint=OTEL_EXPORTER_OTLP_ENDPOINT)
            provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
            logger.info(f"OTLP tracing enabled: {OTEL_EXPORTER_OTLP_ENDPOINT}")
        except ImportError:
            logger.warning(
                "opentelemetry-exporter-otlp-proto-grpc not installed; "
                "falling back to console exporter"
            )
            provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
    else:
        provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
        logger.info("Tracing enabled (console exporter)")

    trace.set_tracer_provider(provider)
    return provider


class Tracer:
    """OpenTelemetry tracing wrapper.

    Same interface as the former LangfuseTracer:
    - trace(name) context manager for top-level traces
    - span(name) context manager for nested spans
    - event(name, data) for discrete events

    If tracing is disabled, all operations are no-ops.
    """

    def __init__(self) -> None:
        self._provider = _build_tracer_provider()
        self._tracer = (
            trace.get_tracer("gatsbyai") if self._provider else None
        )
        self._span_stack: list[Any] = []

    @property
    def enabled(self) -> bool:
        return self._tracer is not None

    @contextmanager
    def trace(
        self, name: str, metadata: dict[str, Any] | None = None
    ) -> Generator[None, None, None]:
        """Start a new trace (top-level span).

        Usage:
            with tracer.trace("gatsby_analysis"):
                ...
        """
        if not self.enabled:
            yield
            return

        assert self._tracer is not None
        with self._tracer.start_as_current_span(name) as span:
            if metadata:
                for k, v in metadata.items():
                    span.set_attribute(f"meta.{k}", str(v))
            self._span_stack.append(span)
            try:
                yield
            finally:
                if self._span_stack and self._span_stack[-1] is span:
                    self._span_stack.pop()

    @contextmanager
    def span(
        self, name: str, metadata: dict[str, Any] | None = None
    ) -> Generator[None, None, None]:
        """Create a span under current trace or parent span.

        Usage:
            with tracer.span("research_phase"):
                ...
        """
        if not self.enabled:
            yield
            return

        assert self._tracer is not None
        start_time = time.time()

        with self._tracer.start_as_current_span(name) as span:
            if metadata:
                for k, v in metadata.items():
                    span.set_attribute(f"meta.{k}", str(v))
            self._span_stack.append(span)
            try:
                yield
            finally:
                elapsed_ms = (time.time() - start_time) * 1000
                span.set_attribute("duration_ms", round(elapsed_ms, 2))
                if self._span_stack and self._span_stack[-1] is span:
                    self._span_stack.pop()

    def event(self, name: str, data: dict[str, Any] | None = None) -> None:
        """Log a discrete event under the current span.

        Args:
            name: Event name (e.g., "R-001_check").
            data: Event data payload.
        """
        if not self.enabled:
            return

        current_span = trace.get_current_span()
        if current_span and current_span.is_recording():
            attributes = {k: str(v) for k, v in (data or {}).items()}
            current_span.add_event(name, attributes=attributes)


# Backward-compatible alias
LangfuseTracer = Tracer
