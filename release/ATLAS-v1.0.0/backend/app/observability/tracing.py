"""Context-propagated request tracing and span tracking for ATLAS."""

import time
import uuid
from contextlib import contextmanager
from typing import Any, Dict, List, Optional
from app.observability.correlation import get_correlation_id


class Span:
    """Represents a single measured operation within an execution trace."""

    def __init__(
        self,
        name: str,
        trace_id: str,
        parent_span_id: Optional[str] = None,
        tags: Optional[Dict[str, Any]] = None,
    ):
        self.name = name
        self.trace_id = trace_id
        self.span_id = f"span_{uuid.uuid4().hex[:8]}"
        self.parent_span_id = parent_span_id
        self.tags = tags or {}
        self.start_time: float = 0.0
        self.end_time: float = 0.0
        self.duration_ms: float = 0.0
        self.status: str = "ok"
        self.error: Optional[str] = None

    def start(self) -> "Span":
        self.start_time = time.perf_counter()
        return self

    def finish(self, status: str = "ok", error: Optional[str] = None) -> "Span":
        self.end_time = time.perf_counter()
        self.duration_ms = round((self.end_time - self.start_time) * 1000, 2)
        self.status = status
        self.error = error
        return self

    def set_tag(self, key: str, value: Any) -> None:
        self.tags[key] = value

    def to_dict(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "parent_span_id": self.parent_span_id,
            "duration_ms": self.duration_ms,
            "status": self.status,
            "error": self.error,
            "tags": self.tags,
        }


class Tracer:
    """In-memory trace recorder collecting execution spans."""

    def __init__(self):
        self._spans: List[Span] = []

    @contextmanager
    def start_span(
        self,
        name: str,
        tags: Optional[Dict[str, Any]] = None,
        trace_id: Optional[str] = None,
    ):
        t_id = trace_id or get_correlation_id()
        span = Span(name=name, trace_id=t_id, tags=tags)
        span.start()
        try:
            yield span
            span.finish(status="ok")
        except Exception as exc:
            span.finish(status="error", error=str(exc))
            raise
        finally:
            self._spans.append(span)

    def get_recent_spans(self, limit: int = 100) -> List[Dict[str, Any]]:
        return [s.to_dict() for s in self._spans[-limit:]]

    def clear(self) -> None:
        self._spans.clear()


# Global tracer instance
tracer = Tracer()
