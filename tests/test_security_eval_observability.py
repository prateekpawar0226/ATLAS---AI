from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.observability.tracer import ObservabilityTracer


def test_observability_redacts_auth_headers_and_secrets():
    """Verify secrets and bearer tokens in tracing payloads are completely masked."""
    tracer = ObservabilityTracer()
    payload = {
        "authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "api_key": "sk-proj-1234567890abcdef",
        "secret_token": "super_secret_internal_token",
        "password": "MasterAdminPassword123!",
        "safe_key": "safe_value",
    }
    with tracer.trace_stage("REQUEST", payload):
        pass

    stage = tracer.stages[0]
    assert stage.metadata["authorization"] == "[REDACTED]"
    assert stage.metadata["api_key"] == "[REDACTED]"
    assert stage.metadata["secret_token"] == "[REDACTED]"
    assert stage.metadata["password"] == "[REDACTED]"
    assert stage.metadata["safe_key"] == "safe_value"


def test_evaluation_case_sql_and_script_injection_treated_as_plain_text(client: TestClient, db_session: Session):
    """Verify SQL injection strings and JS script tags in test cases are stored safely without execution."""
    malicious_question = "'; DROP TABLE evaluation_cases; -- <script>alert('xss')</script>"
    payload = {
        "category": "security_test",
        "question": malicious_question,
        "expected_answer_facts": ["safe"],
        "expected_sources": [],
        "expected_tools": [],
    }

    res = client.post("/api/v1/evaluations/cases", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["question"] == malicious_question

    # Ensure evaluation_cases table remains intact
    cases_res = client.get("/api/v1/evaluations/cases")
    assert cases_res.status_code == 200
    assert cases_res.json()["total_cases"] >= 1
