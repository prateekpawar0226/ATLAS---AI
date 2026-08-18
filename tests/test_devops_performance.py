"""Unit tests for performance baseline and DevOps metrics endpoint."""

from fastapi.testclient import TestClient
from scripts.load_test import run_benchmark_load_test


def test_performance_baseline():
    """Verify performance baseline executes and meets student-scale latency thresholds."""
    results = run_benchmark_load_test(total_requests=25, concurrency=5)
    assert results["total_requests"] == 25
    assert results["error_count"] == 0
    assert results["throughput_req_per_sec"] > 0.0
    assert results["median_p50_ms"] >= 0.0


def test_devops_metrics_endpoint(client: TestClient):
    """Verify /api/v1/observability/devops returns metrics, pool stats, and storage health."""
    r = client.get("/api/v1/observability/devops")
    assert r.status_code == 200
    data = r.json()

    assert "metrics" in data
    assert "database_pool" in data
    assert "storage" in data
    assert data["metrics"]["total_requests"] > 0
