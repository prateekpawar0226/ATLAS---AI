"""In-memory metrics collector supporting Counter, Gauge, and Histogram abstractions."""

import math
import threading
from collections import defaultdict
from typing import Any, Dict, List, Optional


def calculate_percentile(values: List[float], percentile: float) -> float:
    """Calculates percentile (e.g. 50.0 for P50, 95.0 for P95, 99.0 for P99).
    Returns 0.0 if values list is empty.
    """
    if not values:
        return 0.0

    sorted_vals = sorted(values)
    n = len(sorted_vals)
    if n == 1:
        return round(sorted_vals[0], 2)

    p = max(0.0, min(100.0, percentile)) / 100.0
    rank = p * (n - 1)
    lower_idx = math.floor(rank)
    upper_idx = math.ceil(rank)

    if lower_idx == upper_idx:
        return round(sorted_vals[int(rank)], 2)

    weight = rank - lower_idx
    interpolated = (1.0 - weight) * sorted_vals[lower_idx] + weight * sorted_vals[upper_idx]
    return round(interpolated, 2)


def aggregate_latency_statistics(values: List[float]) -> Dict[str, Any]:
    """Generates standard aggregate latency summary (count, avg, min, max, p50, p95, p99)."""
    if not values:
        return {
            "count": 0,
            "avg_ms": 0.0,
            "min_ms": 0.0,
            "max_ms": 0.0,
            "p50_ms": 0.0,
            "p95_ms": 0.0,
            "p99_ms": 0.0,
            "sample_size_label": "0 samples",
        }

    count = len(values)
    avg_ms = round(sum(values) / count, 2)
    min_ms = round(min(values), 2)
    max_ms = round(max(values), 2)
    p50_ms = calculate_percentile(values, 50.0)
    p95_ms = calculate_percentile(values, 95.0)
    p99_ms = calculate_percentile(values, 99.0)

    return {
        "count": count,
        "avg_ms": avg_ms,
        "min_ms": min_ms,
        "max_ms": max_ms,
        "p50_ms": p50_ms,
        "p95_ms": p95_ms,
        "p99_ms": p99_ms,
        "sample_size_label": f"{count} samples",
    }


class Counter:
    """Thread-safe monotonic counter."""

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self._value = 0
        self._lock = threading.Lock()

    def inc(self, amount: int = 1) -> None:
        with self._lock:
            self._value += max(0, amount)

    def get(self) -> int:
        with self._lock:
            return self._value

    @property
    def value(self) -> int:
        return self.get()

    def reset(self) -> None:
        with self._lock:
            self._value = 0


class Gauge:
    """Thread-safe gauge representing an arbitrary variable value."""

    def __init__(self, name: str, description: str = ""):
        self.name = name
        self.description = description
        self._value: float = 0.0
        self._lock = threading.Lock()

    def set(self, value: float) -> None:
        with self._lock:
            self._value = float(value)

    def inc(self, amount: float = 1.0) -> None:
        with self._lock:
            self._value += amount

    def dec(self, amount: float = 1.0) -> None:
        with self._lock:
            self._value -= amount

    def get(self) -> float:
        with self._lock:
            return self._value

    def reset(self) -> None:
        with self._lock:
            self._value = 0.0


class Histogram:
    """Thread-safe histogram tracking statistical distribution and percentiles."""

    def __init__(self, name: str, max_samples: int = 2000, description: str = ""):
        self.name = name
        self.max_samples = max_samples
        self.description = description
        self._samples: List[float] = []
        self._lock = threading.Lock()

    def observe(self, value: float) -> None:
        with self._lock:
            if len(self._samples) >= self.max_samples:
                self._samples.pop(0)
            self._samples.append(float(value))

    def get_summary(self) -> Dict[str, Any]:
        with self._lock:
            samples_copy = list(self._samples)
        return aggregate_latency_statistics(samples_copy)

    def reset(self) -> None:
        with self._lock:
            self._samples.clear()


class MetricsCollector:
    """Central internal metrics collector for ATLAS."""

    def __init__(self):
        self._lock = threading.Lock()

        # 1. HTTP Metrics
        self.http_requests_total = Counter("http_requests_total", "Total HTTP requests served")
        self.http_errors_total = Counter("http_errors_total", "Total HTTP 4xx/5xx responses")
        self.http_status_counts: Dict[int, int] = defaultdict(int)
        self.http_latency_ms = Histogram("http_latency_ms", description="HTTP request duration in ms")

        # 2. Database Metrics
        self.db_queries_total = Counter("db_queries_total", "Total database queries executed")
        self.db_errors_total = Counter("db_errors_total", "Total database query errors")
        self.db_query_duration_ms = Histogram("db_query_duration_ms", description="Database query duration in ms")

        # 3. AI Gateway Metrics
        self.ai_gateway_requests_total = Counter("ai_gateway_requests_total", "Total AI gateway provider requests")
        self.ai_gateway_failures_total = Counter("ai_gateway_failures_total", "Total AI gateway provider failures")
        self.ai_gateway_latency_ms = Histogram("ai_gateway_latency_ms", description="AI gateway response latency in ms")

        # 4. Connector Metrics
        self.connector_requests_total = Counter("connector_requests_total", "Total external connector operations")
        self.connector_failures_total = Counter("connector_failures_total", "Total external connector operation failures")

        # 5. Workflow & Task Metrics
        self.workflow_tasks_completed_total = Counter("workflow_tasks_completed_total", "Total tasks completed")
        self.workflow_tasks_failed_total = Counter("workflow_tasks_failed_total", "Total tasks failed")

        # 6. Guardrails & Safety Metrics
        self.guardrail_blocks_total = Counter("guardrail_blocks_total", "Total guardrail interventions/blocks")
        self.review_requests_total = Counter("review_requests_total", "Total review queue items generated")

        # 7. Auth & Quota Metrics
        self.auth_failures_total = Counter("auth_failures_total", "Total authentication/login failures")
        self.quota_blocks_total = Counter("quota_blocks_total", "Total requests rejected due to plan quota limits")

        # 8. RAG & Memory Metrics
        self.memory_retrieval_duration_ms = Histogram("memory_retrieval_duration_ms", description="Memory query latency in ms")
        self.rag_retrieval_duration_ms = Histogram("rag_retrieval_duration_ms", description="RAG search latency in ms")

        # 9. Gauge Metrics
        self.active_employees_gauge = Gauge("active_employees_gauge", "Currently active AI employees")
        self.pending_approvals_gauge = Gauge("pending_approvals_gauge", "Currently pending human approvals")

    def record_http_request(self, status_code: int, duration_ms: float) -> None:
        self.http_requests_total.inc()
        with self._lock:
            self.http_status_counts[status_code] += 1
        if status_code >= 400:
            self.http_errors_total.inc()
        self.http_latency_ms.observe(duration_ms)

    def record_db_query(self, duration_ms: float, error: bool = False) -> None:
        self.db_queries_total.inc()
        if error:
            self.db_errors_total.inc()
        self.db_query_duration_ms.observe(duration_ms)

    def record_ai_request(self, duration_ms: float, error: bool = False) -> None:
        self.ai_gateway_requests_total.inc()
        if error:
            self.ai_gateway_failures_total.inc()
        self.ai_gateway_latency_ms.observe(duration_ms)

    def record_connector_operation(self, error: bool = False) -> None:
        self.connector_requests_total.inc()
        if error:
            self.connector_failures_total.inc()

    def record_guardrail_block(self) -> None:
        self.guardrail_blocks_total.inc()

    def record_quota_block(self) -> None:
        self.quota_blocks_total.inc()

    def get_summary(self) -> Dict[str, Any]:
        with self._lock:
            status_copy = dict(self.http_status_counts)

        return {
            "http": {
                "requests_total": self.http_requests_total.get(),
                "errors_total": self.http_errors_total.get(),
                "status_counts": status_copy,
                "latency": self.http_latency_ms.get_summary(),
            },
            "database": {
                "queries_total": self.db_queries_total.get(),
                "errors_total": self.db_errors_total.get(),
                "latency": self.db_query_duration_ms.get_summary(),
            },
            "ai_gateway": {
                "requests_total": self.ai_gateway_requests_total.get(),
                "failures_total": self.ai_gateway_failures_total.get(),
                "latency": self.ai_gateway_latency_ms.get_summary(),
            },
            "connectors": {
                "requests_total": self.connector_requests_total.get(),
                "failures_total": self.connector_failures_total.get(),
            },
            "workflows": {
                "tasks_completed_total": self.workflow_tasks_completed_total.get(),
                "tasks_failed_total": self.workflow_tasks_failed_total.get(),
            },
            "guardrails": {
                "blocks_total": self.guardrail_blocks_total.get(),
                "review_requests_total": self.review_requests_total.get(),
            },
            "auth_and_quotas": {
                "auth_failures_total": self.auth_failures_total.get(),
                "quota_blocks_total": self.quota_blocks_total.get(),
            },
            "retrieval": {
                "memory_latency": self.memory_retrieval_duration_ms.get_summary(),
                "rag_latency": self.rag_retrieval_duration_ms.get_summary(),
            },
            "gauges": {
                "active_employees": self.active_employees_gauge.get(),
                "pending_approvals": self.pending_approvals_gauge.get(),
            },
        }

    def get_snapshot(self) -> Dict[str, Any]:
        """Provides flat and categorized snapshot for full backward compatibility."""
        summary = self.get_summary()
        summary["total_requests"] = self.http_requests_total.value
        summary["error_requests"] = self.http_errors_total.value
        summary["error_count"] = self.http_errors_total.value
        summary["requests_total"] = self.http_requests_total.value
        summary["status_counts"] = dict(self.http_status_counts)
        return summary

    def reset_all(self) -> None:
        """Resets all metrics back to baseline for test isolation."""
        with self._lock:
            self.http_requests_total.reset()
            self.http_errors_total.reset()
            self.http_status_counts.clear()
            self.http_latency_ms.reset()
            self.db_queries_total.reset()
            self.db_errors_total.reset()
            self.db_query_duration_ms.reset()
            self.ai_gateway_requests_total.reset()
            self.ai_gateway_failures_total.reset()
            self.ai_gateway_latency_ms.reset()
            self.connector_requests_total.reset()
            self.connector_failures_total.reset()
            self.workflow_tasks_completed_total.reset()
            self.workflow_tasks_failed_total.reset()
            self.guardrail_blocks_total.reset()
            self.review_requests_total.reset()
            self.auth_failures_total.reset()
            self.quota_blocks_total.reset()
            self.memory_retrieval_duration_ms.reset()
            self.rag_retrieval_duration_ms.reset()
            self.active_employees_gauge.reset()
            self.pending_approvals_gauge.reset()


# Global metrics collector instance
metrics_collector = MetricsCollector()
