"""Security tests verifying strict multi-tenant isolation and IDOR defense across all analytics endpoints."""

import uuid
from datetime import datetime, timezone
import pytest
from fastapi.testclient import TestClient
from app.models.organization import Organization
from app.models.user import User
from app.models.membership import Membership
from app.models.task import Task
from app.models.insight import Insight
from app.auth.tokens import TokenService


from app.models.employee import Employee


@pytest.fixture
def org_a_setup(db_session):
    org = Organization(id=str(uuid.uuid4()), name="Org Alpha", slug="org-alpha")
    user = User(
        id=str(uuid.uuid4()),
        email="alpha_owner@example.com",
        password_hash="hash",
        display_name="Alpha Owner",
        status="ACTIVE",
    )
    emp = Employee(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        name="Alpha AI",
        role="Operations",
        responsibilities="Alpha operations",
        system_instructions="Handle alpha operations.",
        status="active",
    )
    db_session.add_all([org, user, emp])
    db_session.commit()

    mem = Membership(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        user_id=user.id,
        role="OWNER",
        status="ACTIVE",
    )
    # Add an active task to Org A
    task = Task(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        employee_id=emp.id,
        title="Alpha Task",
        status="COMPLETED",
    )
    db_session.add_all([mem, task])
    db_session.commit()

    token = TokenService.create_access_token(user.id, extra_claims={"org_id": org.id, "role": "OWNER"})
    return {"org": org, "user": user, "token": token, "task": task}


@pytest.fixture
def org_b_setup(db_session):
    org = Organization(id=str(uuid.uuid4()), name="Org Beta", slug="org-beta")
    user = User(
        id=str(uuid.uuid4()),
        email="beta_owner@example.com",
        password_hash="hash",
        display_name="Beta Owner",
        status="ACTIVE",
    )
    emp = Employee(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        name="Beta AI",
        role="Operations",
        responsibilities="Beta operations",
        system_instructions="Handle beta operations.",
        status="active",
    )
    db_session.add_all([org, user, emp])
    db_session.commit()

    mem = Membership(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        user_id=user.id,
        role="OWNER",
        status="ACTIVE",
    )
    # Add an active task and insight to Org B
    task = Task(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        employee_id=emp.id,
        title="Beta Task",
        status="FAILED",
    )
    insight = Insight(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        type="SECURITY",
        severity="CRITICAL",
        title="Beta Confidential Insight",
        description="Confidential insight for Org Beta",
        evidence={"leak": True},
        status="ACTIVE",
    )
    db_session.add_all([mem, task, insight])
    db_session.commit()

    token = TokenService.create_access_token(user.id, extra_claims={"org_id": org.id, "role": "OWNER"})
    return {"org": org, "user": user, "token": token, "task": task, "insight": insight}


def test_cross_tenant_analytics_idor_blocked(client: TestClient, org_a_setup, org_b_setup):
    """Verifies that Org A user cannot query Org B analytics using org_id override or IDOR manipulation."""
    headers_a = {
        "Authorization": f"Bearer {org_a_setup['token']}",
        "X-Organization-Id": org_a_setup["org"].id,
    }
    org_b_id = org_b_setup["org"].id

    endpoints = [
        f"/api/v1/analytics/overview?org_id={org_b_id}",
        f"/api/v1/analytics/tasks?org_id={org_b_id}",
        f"/api/v1/analytics/employees?org_id={org_b_id}",
        f"/api/v1/analytics/workflows?org_id={org_b_id}",
        f"/api/v1/analytics/tools?org_id={org_b_id}",
        f"/api/v1/analytics/connectors?org_id={org_b_id}",
        f"/api/v1/analytics/safety?org_id={org_b_id}",
        f"/api/v1/analytics/memory?org_id={org_b_id}",
        f"/api/v1/analytics/reviews?org_id={org_b_id}",
        f"/api/v1/analytics/reliability?org_id={org_b_id}",
        f"/api/v1/analytics/usage?org_id={org_b_id}",
        f"/api/v1/analytics/trends?org_id={org_b_id}",
        f"/api/v1/analytics/insights?org_id={org_b_id}",
        f"/api/v1/analytics/export?category=overview&org_id={org_b_id}",
    ]

    for ep in endpoints:
        resp = client.get(ep, headers=headers_a)
        assert resp.status_code == 403, f"Endpoint {ep} allowed unauthorized cross-tenant access ({resp.status_code})"


def test_cross_tenant_insight_mutation_blocked(client: TestClient, org_a_setup, org_b_setup):
    """Verifies that Org A cannot acknowledge or dismiss an insight belonging to Org B."""
    headers_a = {
        "Authorization": f"Bearer {org_a_setup['token']}",
        "X-Organization-Id": org_a_setup["org"].id,
    }
    org_b_insight_id = org_b_setup["insight"].id

    resp = client.patch(
        f"/api/v1/analytics/insights/{org_b_insight_id}",
        json={"status": "DISMISSED"},
        headers=headers_a,
    )
    assert resp.status_code == 404  # Scoped query does not find Org B insight under Org A context


def test_tenant_data_aggregation_purity(client: TestClient, org_a_setup, org_b_setup):
    """Verifies that Org A's analytics summary exclusively calculates Org A records."""
    headers_a = {
        "Authorization": f"Bearer {org_a_setup['token']}",
        "X-Organization-Id": org_a_setup["org"].id,
    }
    resp_a = client.get("/api/v1/analytics/overview", headers=headers_a)
    assert resp_a.status_code == 200
    data_a = resp_a.json()
    assert data_a["total_tasks"] == 1
    assert data_a["completed_tasks"] == 1
    assert data_a["failed_tasks"] == 0

    headers_b = {
        "Authorization": f"Bearer {org_b_setup['token']}",
        "X-Organization-Id": org_b_setup["org"].id,
    }
    resp_b = client.get("/api/v1/analytics/overview", headers=headers_b)
    assert resp_b.status_code == 200
    data_b = resp_b.json()
    assert data_b["total_tasks"] == 1
    assert data_b["completed_tasks"] == 0
    assert data_b["failed_tasks"] == 1

