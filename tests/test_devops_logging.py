"""Unit tests for structured logging, sensitive data scrubbing, and correlation IDs."""

import json
import logging
from fastapi.testclient import TestClient
from app.core.logging import JSONFormatter, SensitiveDataFilter, redact_sensitive_text, request_id_ctx_var


def test_sensitive_text_redaction():
    """Verify regex redacts bearer tokens, passwords, API keys, and private keys."""
    raw_bearer = "User sent header Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.signature"
    assert "eyJ" not in redact_sensitive_text(raw_bearer)
    assert "[REDACTED]" in redact_sensitive_text(raw_bearer)

    raw_openai_key = "Connecting with API key sk-proj-12345678901234567890"
    assert "sk-proj" not in redact_sensitive_text(raw_openai_key)
    assert "[REDACTED_OPENAI_KEY]" in redact_sensitive_text(raw_openai_key)

    raw_pwd = "Failed login with password: secret_password_999"
    assert "secret_password_999" not in redact_sensitive_text(raw_pwd)
    assert "[REDACTED]" in redact_sensitive_text(raw_pwd)


def test_json_formatter_structure():
    """Verify JSONFormatter produces structured JSON with expected metadata fields."""
    formatter = JSONFormatter()
    record = logging.LogRecord(
        name="atlas.test",
        level=logging.INFO,
        pathname="test.py",
        lineno=10,
        msg="Test event message",
        args=(),
        exc_info=None,
    )
    request_id_ctx_var.set("req_test_12345")
    formatted = formatter.format(record)
    obj = json.loads(formatted)

    assert obj["message"] == "Test event message"
    assert obj["level"] == "INFO"
    assert obj["service"] == "atlas-backend"
    assert obj["request_id"] == "req_test_12345"
    assert "timestamp" in obj


def test_request_id_header_propagation(client: TestClient):
    """Verify request ID is extracted or generated and returned in X-Request-ID response header."""
    # 1. Custom incoming ID
    custom_id = "req_custom_trace_999"
    r = client.get("/health/live", headers={"X-Request-ID": custom_id})
    assert r.status_code == 200
    assert r.headers.get("X-Request-ID") == custom_id

    # 2. Auto-generated ID
    r2 = client.get("/health/live")
    assert r2.status_code == 200
    assert r2.headers.get("X-Request-ID") is not None
    assert r2.headers.get("X-Request-ID").startswith("req_")
