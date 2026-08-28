"""Unit tests for security headers, secret scanning, and maintenance tasks."""

import os
from fastapi.testclient import TestClient
from app.core.maintenance import run_system_maintenance
from scripts.secret_scan import scan_repository_for_secrets


def test_security_headers(client: TestClient):
    """Verify standard security headers are injected into HTTP responses."""
    r = client.get("/health/live")
    assert r.status_code == 200
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"
    assert r.headers.get("Referrer-Policy") == "strict-origin-when-cross-origin"


def test_repository_secret_scanner():
    """Verify secret scanner executes cleanly on backend core directory."""
    backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend", "app", "core"))
    results = scan_repository_for_secrets(backend_dir)
    assert len(results["findings"]) == 0
    assert len(results["sensitive_files"]) == 0


def test_maintenance_execution(db_session):
    """Verify system maintenance executes token, review, and backup operations without errors."""
    res = run_system_maintenance(db_session)
    assert res["status"] == "success"
    assert "duration_ms" in res
