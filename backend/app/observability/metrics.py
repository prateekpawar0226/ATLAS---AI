import math
from typing import Any, Dict, List


def calculate_percentile(values: List[float], percentile: float) -> float:
    """Calculates percentile (e.g. 50.0 for P50, 95.0 for P95) using nearest-rank / linear interpolation.

    Returns 0.0 if values list is empty.
    """
    if not values:
        return 0.0

    sorted_vals = sorted(values)
    n = len(sorted_vals)
    if n == 1:
        return round(sorted_vals[0], 2)

    # Convert percentile (0-100) to 0.0-1.0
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
    """Generates standard aggregate latency summary (count, avg, min, max, p50, p95)."""
    if not values:
        return {
            "count": 0,
            "avg_ms": 0.0,
            "min_ms": 0.0,
            "max_ms": 0.0,
            "p50_ms": 0.0,
            "p95_ms": 0.0,
            "sample_size_label": "0 samples",
        }

    count = len(values)
    avg_ms = round(sum(values) / count, 2)
    min_ms = round(min(values), 2)
    max_ms = round(max(values), 2)
    p50_ms = calculate_percentile(values, 50.0)
    p95_ms = calculate_percentile(values, 95.0)

    return {
        "count": count,
        "avg_ms": avg_ms,
        "min_ms": min_ms,
        "max_ms": max_ms,
        "p50_ms": p50_ms,
        "p95_ms": p95_ms,
        "sample_size_label": f"{count} samples",
    }


import threading
import time
from collections import defaultdict


class MetricsCollector:
    """Thread-safe in-memory operational telemetry metrics accumulator."""

    def __init__(self):
        self._lock = threading.Lock()
        self._total_requests = 0
        self._status_counts: Dict[int, int] = defaultdict(int)
        self._error_counts: Dict[str, int] = defaultdict(int)
        self._tool_calls: Dict[str, int] = defaultdict(int)
        self._tool_failures: Dict[str, int] = defaultdict(int)
        self._guardrail_blocks: Dict[str, int] = defaultdict(int)
        self._quota_exhaustions: Dict[str, int] = defaultdict(int)
        self._recent_latencies: List[float] = []
        self._max_recent_latencies = 1000
        self._start_time = time.time()

    def record_http_request(self, status_code: int, duration_ms: float) -> None:
        with self._lock:
            self._total_requests += 1
            self._status_counts[status_code] += 1
            self._recent_latencies.append(duration_ms)
            if len(self._recent_latencies) > self._max_recent_latencies:
                self._recent_latencies.pop(0)

    def record_error(self, category: str) -> None:
        with self._lock:
            self._error_counts[category] += 1

    def record_tool_call(self, tool_name: str, success: bool) -> None:
        with self._lock:
            self._tool_calls[tool_name] += 1
            if not success:
                self._tool_failures[tool_name] += 1

    def record_guardrail_block(self, stage: str) -> None:
        with self._lock:
            self._guardrail_blocks[stage] += 1

    def record_quota_exhaustion(self, metric: str) -> None:
        with self._lock:
            self._quota_exhaustions[metric] += 1

    def get_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            uptime_seconds = round(time.time() - self._start_time, 2)
            latencies = list(self._recent_latencies)
            stats = aggregate_latency_statistics(latencies)

            return {
                "uptime_seconds": uptime_seconds,
                "total_requests": self._total_requests,
                "status_counts": dict(self._status_counts),
                "error_categories": dict(self._error_counts),
                "tool_calls": dict(self._tool_calls),
                "tool_failures": dict(self._tool_failures),
                "guardrail_blocks": dict(self._guardrail_blocks),
                "quota_exhaustions": dict(self._quota_exhaustions),
                "latency_summary_ms": stats,
            }


# Global singleton instance
metrics_collector = MetricsCollector()

