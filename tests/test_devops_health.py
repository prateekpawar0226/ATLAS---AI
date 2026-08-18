"""Unit tests for liveness, readiness, full health, and storage diagnostics."""

from fastapi.testclient import TestClient
from app.core.storage_health import get_storage_health


def test_liveness_probe(client: TestClient):
    """Verify /health/live returns 200 OK with process status."""
    r = client.get("/health/live")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "alive"
    assert "version" in data
    assert "timestamp" in data


def test_readiness_probe_healthy(monkeypatch, client: TestClient):
    """Verify /health/ready returns 200 OK when database is connected."""
    def mock_db_health_up():
        return {
            "status": "connected",
            "latency_ms": 2.5,
            "message": "Database connection healthy.",
            "error": None,
        }

    monkeypatch.setattr("app.api.v1.endpoints.health.check_database_health", mock_db_health_up)

    r = client.get("/health/ready")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ready"
    assert "database" in data
    assert data["database"]["status"] == "connected"


def test_readiness_probe_graceful_degradation(monkeypatch, client: TestClient):
    """Verify /health/ready returns 503 without crashing when database is unreachable."""
    def mock_db_health_down():
        return {
            "status": "disconnected",
            "latency_ms": 10.0,
            "message": "Database is unreachable.",
            "error": "Connection refused",
        }

    monkeypatch.setattr("app.api.v1.endpoints.health.check_database_health", mock_db_health_down)

    r = client.get("/health/ready")
    assert r.status_code == 503
    data = r.json()
    assert data["status"] == "not_ready"
    assert data["database"]["status"] == "disconnected"

    # Verify liveness still succeeds even when DB is down!
    live_resp = client.get("/health/live")
    assert live_resp.status_code == 200
    assert live_resp.json()["status"] == "alive"


def test_full_health_check(client: TestClient):
    """Verify /health returns 200 OK with database connection details."""
    r = client.get("/health")
    assert r.status_code == 200
    data = r.json()
    assert data["status"] == "ok"
    assert "database" in data


def test_storage_health_inspection():
    """Verify storage health inspects disk space and directory sizes."""
    storage = get_storage_health()
    assert "status" in storage
    assert storage["status"] in ["healthy", "warning", "critical", "unknown"]
    assert "disk_total_bytes" in storage
    assert "uploads_size_bytes" in storage
