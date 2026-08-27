import time
import uuid
from contextlib import contextmanager
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class StageRecord(BaseModel):
    stage: str
    status: str = "success"  # success, error
    duration_ms: float = 0.0
    error_category: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ObservabilityTracer:
    """Manages structured stage tracing and latency measurement for an individual AI request lifecycle."""

    def __init__(self, request_id: Optional[str] = None, employee_id: str = "", conversation_id: str = ""):
        self.request_id = request_id or f"req_{uuid.uuid4().hex[:12]}"
        self.employee_id = employee_id
        self.conversation_id = conversation_id
        self.start_timestamp = time.perf_counter()
        self.stages: List[StageRecord] = []
        self.overall_status = "success"
        self.error_category: Optional[str] = None
        self.tool_call_count = 0
        self.retrieval_count = 0

    @contextmanager
    def trace_stage(self, stage_name: str, metadata: Optional[Dict[str, Any]] = None):
        """Context manager to measure the execution duration and status of a lifecycle stage."""
        stage_start = time.perf_counter()
        record = StageRecord(
            stage=stage_name,
            metadata=self._sanitize_metadata(metadata or {}),
        )
        try:
            yield record
            record.duration_ms = round((time.perf_counter() - stage_start) * 1000, 2)
            record.status = "success"
        except Exception as exc:
            record.duration_ms = round((time.perf_counter() - stage_start) * 1000, 2)
            record.status = "error"
            record.error_category = self._categorize_error(exc)
            self.overall_status = "error"
            if not self.error_category:
                self.error_category = record.error_category
            raise
        finally:
            self.stages.append(record)

    def record_stage_manual(
        self,
        stage_name: str,
        duration_ms: float,
        status: str = "success",
        error_category: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        """Manually records an already measured stage."""
        self.stages.append(
            StageRecord(
                stage=stage_name,
                duration_ms=round(duration_ms, 2),
                status=status,
                error_category=error_category,
                metadata=self._sanitize_metadata(metadata or {}),
            )
        )
        if status != "success":
            self.overall_status = "error"
            if error_category and not self.error_category:
                self.error_category = error_category

    @property
    def total_latency_ms(self) -> float:
        return round((time.perf_counter() - self.start_timestamp) * 1000, 2)

    def get_stage_latency_ms(self, stage_name: str) -> float:
        """Sums duration of all records matching stage_name."""
        return round(sum(s.duration_ms for s in self.stages if s.stage.upper() == stage_name.upper()), 2)

    @staticmethod
    def _categorize_error(exc: Exception) -> str:
        """Classifies exception into standardized error categories."""
        msg = str(exc).lower()
        if "timeout" in msg:
            return "timeout"
        if "rate limit" in msg or "429" in msg:
            return "rate_limit"
        if "validation" in msg or "invalid" in msg or "valueerror" in msg:
            return "validation_error"
        if "tool" in msg:
            return "tool_error"
        return "provider_error"

    @staticmethod
    def _sanitize_metadata(data: Dict[str, Any]) -> Dict[str, Any]:
        """Redacts sensitive keys from tracing metadata."""
        sensitive_keys = {"api_key", "password", "token", "secret", "authorization", "auth"}
        clean = {}
        for k, v in data.items():
            if any(s in k.lower() for s in sensitive_keys):
                clean[k] = "[REDACTED]"
            elif isinstance(v, str) and len(v) > 500:
                clean[k] = v[:500] + "... [TRUNCATED]"
            else:
                clean[k] = v
        return clean
