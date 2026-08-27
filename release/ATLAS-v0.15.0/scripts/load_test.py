"""Lightweight load tester and performance benchmarking script."""

import time
import sys
import os
import concurrent.futures
from typing import List, Dict, Any

# Ensure backend can be imported for TestClient benchmarking if needed
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))


def run_benchmark_load_test(total_requests: int = 100, concurrency: int = 10) -> Dict[str, Any]:
    """Runs a local performance baseline using FastAPI TestClient to measure throughput and latency percentiles."""
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)
    latencies: List[float] = []
    errors = 0

    def single_request(idx: int) -> float:
        nonlocal errors
        start = time.perf_counter()
        try:
            r = client.get("/health/live")
            if r.status_code != 200:
                errors += 1
        except Exception:
            errors += 1
        return (time.perf_counter() - start) * 1000.0

    print(f"=== Running Performance Baseline: {total_requests} requests (Concurrency: {concurrency}) ===")
    start_total = time.perf_counter()

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as executor:
        futures = [executor.submit(single_request, i) for i in range(total_requests)]
        for f in concurrent.futures.as_completed(futures):
            latencies.append(f.result())

    total_duration_sec = time.perf_counter() - start_total
    sorted_latencies = sorted(latencies)
    count = len(sorted_latencies)

    avg_ms = round(sum(sorted_latencies) / count, 2) if count > 0 else 0.0
    p50_ms = round(sorted_latencies[int(count * 0.50)], 2) if count > 0 else 0.0
    p95_ms = round(sorted_latencies[int(count * 0.95)], 2) if count > 0 else 0.0
    min_ms = round(sorted_latencies[0], 2) if count > 0 else 0.0
    max_ms = round(sorted_latencies[-1], 2) if count > 0 else 0.0
    throughput = round(total_requests / total_duration_sec, 2) if total_duration_sec > 0 else 0.0
    error_rate = round((errors / total_requests) * 100.0, 2)

    results = {
        "total_requests": total_requests,
        "concurrency": concurrency,
        "total_duration_sec": round(total_duration_sec, 3),
        "throughput_req_per_sec": throughput,
        "min_latency_ms": min_ms,
        "avg_latency_ms": avg_ms,
        "median_p50_ms": p50_ms,
        "p95_latency_ms": p95_ms,
        "max_latency_ms": max_ms,
        "error_count": errors,
        "error_rate_pct": error_rate,
    }

    print(f"[OK] Benchmark Complete:")
    print(f"     Throughput: {throughput} req/s")
    print(f"     Latency: P50 = {p50_ms}ms | P95 = {p95_ms}ms | Avg = {avg_ms}ms")
    print(f"     Error Rate: {error_rate}% ({errors} errors)")

    return results


if __name__ == "__main__":
    run_benchmark_load_test()
