"""Unit tests for standardized API error contracts and zero traceback leakage."""

from fastapi.testclient import TestClient
from app.core.errors import ErrorCategory


def test_404_error_contract(client: TestClient):
    """Verify 404 responses conform to standard error envelope."""
    r = client.get("/api/v1/non_existent_endpoint_123")
    assert r.status_code == 404
    data = r.json()

    assert "error" in data
    assert data["error"]["code"] == ErrorCategory.NOT_FOUND
    assert "message" in data["error"]
    assert "request_id" in data["error"]


def test_422_validation_error_contract(client: TestClient):
    """Verify validation errors conform to standard envelope with details."""
    r = client.post("/api/v1/auth/login", json={"invalid_field": "bad_data"})
    assert r.status_code == 422
    data = r.json()

    assert "error" in data
    assert data["error"]["code"] == ErrorCategory.VALIDATION_ERROR
    assert "details" in data["error"]
    assert "request_id" in data["error"]


def test_saas_quota_exceeded_error_contract(client: TestClient):
    """Verify SaaS QuotaExceededError conforms to standard envelope."""
    from app.saas.exceptions import QuotaExceededError
    from app.core.errors import saas_exception_handler
    from starlette.requests import Request

    exc = QuotaExceededError(quota_key="MAX_TASKS", limit=50.0, used=50.0, requested=1.0)
    req = Request(scope={"type": "http"})
    import asyncio
    resp = asyncio.run(saas_exception_handler(req, exc))
    import json
    body = json.loads(resp.body)

    assert resp.status_code == 403
    assert body["error"]["code"] == "QUOTA_EXCEEDED"
    assert "limit" in body["error"]["details"]
