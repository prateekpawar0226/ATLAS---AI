"""Full REST API integration tests for all Phase 11 analytics endpoints."""

import uuid
from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient
from app.models.organization import Organization
from app.models.user import User
from app.models.membership import Membership
from app.models.employee import Employee
from app.models.task import Task
from app.models.tool_execution import ToolExecution
from app.models.connector import ConnectorAuditEvent, ConnectorConnection
from app.models.guardrail import GuardrailEvent
from app.models.insight import Insight
from app.auth.tokens import TokenService


@pytest.fixture
def analytics_test_env(db_session):
    org = Organization(id=str(uuid.uuid4()), name="Analytics Org", slug="analytics-org")
    user = User(
        id=str(uuid.uuid4()),
        email="analytics_admin@example.com",
        password_hash="hash",
        display_name="Analytics Admin",
        status="ACTIVE",
    )
    db_session.add_all([org, user])
    db_session.commit()

    mem = Membership(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        user_id=user.id,
        role="ADMIN",
        status="ACTIVE",
    )
    emp = Employee(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        name="Data Scientist AI",
        role="Analytics",
        responsibilities="Data analysis and metric calculation",
        system_instructions="Perform deterministic computations.",
        status="active",
    )
    task = Task(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        employee_id=emp.id,
        title="Weekly Metric Aggregation",
        status="COMPLETED",
    )
    tool_ex = ToolExecution(
        id=str(uuid.uuid4()),
        employee_id=emp.id,
        conversation_id="conv-1",
        tool_name="calculator",
        status="success",
        duration_ms=45.0,
    )
    conn = ConnectorConnection(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        connector_type="google_drive",
        display_name="Google Drive Connection",
        status="CONNECTED",
    )
    conn_audit = ConnectorAuditEvent(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        connector_connection_id=conn.id,
        connector_type="google_drive",
        capability="google_drive.files.search",
        action="search_files",
        status="SUCCESS",
        latency_ms=120.0,
        sanitized_details={"query": "financial_report"},
    )
    guardrail_ev = GuardrailEvent(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        employee_id=emp.id,
        event_type="INPUT_VALIDATION",
        decision="ALLOW",
        category="NONE",
        confidence=0.99,
    )
    insight = Insight(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        type="PERFORMANCE",
        severity="INFO",
        title="Operational Insight",
        description="Systems running smoothly",
        evidence={"status": "optimal"},
        status="ACTIVE",
    )

    db_session.add_all([mem, emp, task, tool_ex, conn, conn_audit, guardrail_ev, insight])
    db_session.commit()

    token = TokenService.create_access_token(user.id, extra_claims={"org_id": org.id, "role": "ADMIN"})
    return {"org": org, "user": user, "token": token, "employee": emp, "insight": insight}


def test_analytics_api_endpoints(client: TestClient, analytics_test_env):
    headers = {
        "Authorization": f"Bearer {analytics_test_env['token']}",
        "X-Organization-Id": analytics_test_env["org"].id,
    }

    # 1. Overview
    res = client.get("/api/v1/analytics/overview?window=last_30_days", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total_tasks"] >= 1
    assert data["total_ai_employees"] >= 1
    assert "operational_reliability_score" in data

    # 2. Tasks
    res = client.get("/api/v1/analytics/tasks?window=last_30_days", headers=headers)
    assert res.status_code == 200
    assert "completion_rate" in res.json()

    # 3. Employees
    res = client.get("/api/v1/analytics/employees?window=last_30_days", headers=headers)
    assert res.status_code == 200
    emps = res.json()["employees"]
    assert len(emps) >= 1
    assert "effectiveness_score" in emps[0]

    # 4. Workflows
    res = client.get("/api/v1/analytics/workflows?window=last_30_days", headers=headers)
    assert res.status_code == 200

    # 5. Tools
    res = client.get("/api/v1/analytics/tools?window=last_30_days", headers=headers)
    assert res.status_code == 200
    assert res.json()["total_invocations"] >= 1

    # 6. Connectors
    res = client.get("/api/v1/analytics/connectors?window=last_30_days", headers=headers)
    assert res.status_code == 200
    assert res.json()["total_operations"] >= 1

    # 7. Safety
    res = client.get("/api/v1/analytics/safety?window=last_30_days", headers=headers)
    assert res.status_code == 200

    # 8. Memory
    res = client.get("/api/v1/analytics/memory?window=last_30_days", headers=headers)
    assert res.status_code == 200

    # 9. Reviews
    res = client.get("/api/v1/analytics/reviews?window=last_30_days", headers=headers)
    assert res.status_code == 200

    # 10. Reliability
    res = client.get("/api/v1/analytics/reliability?window=last_30_days", headers=headers)
    assert res.status_code == 200
    assert res.json()["operational_reliability_score"] >= 0.0

    # 11. Usage
    res = client.get("/api/v1/analytics/usage?window=last_30_days", headers=headers)
    assert res.status_code == 200
    assert "estimated_total_tokens" in res.json()

    # 12. Trends
    res = client.get("/api/v1/analytics/trends?window=last_30_days", headers=headers)
    assert res.status_code == 200
    assert "trends" in res.json()

    # 13. Insights list and status update
    res = client.get("/api/v1/analytics/insights", headers=headers)
    assert res.status_code == 200
    insights = res.json()["items"]
    assert len(insights) >= 1

    insight_id = analytics_test_env["insight"].id
    patch_res = client.patch(
        f"/api/v1/analytics/insights/{insight_id}",
        json={"status": "ACKNOWLEDGED"},
        headers=headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "ACKNOWLEDGED"

    # 14. Export (JSON and CSV)
    json_export = client.get("/api/v1/analytics/export?category=overview&format_type=json", headers=headers)
    assert json_export.status_code == 200

    csv_export = client.get("/api/v1/analytics/export?category=overview&format_type=csv", headers=headers)
    assert csv_export.status_code == 200
    assert "text/csv" in csv_export.headers.get("content-type", "")
