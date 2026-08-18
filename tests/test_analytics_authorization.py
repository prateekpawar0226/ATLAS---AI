"""Role-Based Access Control (RBAC) authorization tests for analytics endpoints."""

import uuid
import pytest
from fastapi.testclient import TestClient
from app.models.organization import Organization
from app.models.user import User
from app.models.membership import Membership
from app.models.insight import Insight
from app.auth.tokens import TokenService


@pytest.fixture
def auth_roles_fixture(db_session):
    org = Organization(id=str(uuid.uuid4()), name="RBAC Test Org", slug="rbac-org")
    db_session.add(org)

    roles = ["OWNER", "ADMIN", "MEMBER", "VIEWER"]
    tokens = {}
    users = {}

    for r in roles:
        u = User(
            id=str(uuid.uuid4()),
            email=f"{r.lower()}@example.com",
            password_hash="hash",
            display_name=f"User {r}",
            status="ACTIVE",
        )
        db_session.add(u)
        db_session.commit()

        mem = Membership(
            id=str(uuid.uuid4()),
            organization_id=org.id,
            user_id=u.id,
            role=r,
            status="ACTIVE",
        )
        db_session.add(mem)
        db_session.commit()

        tokens[r] = TokenService.create_access_token(u.id, extra_claims={"org_id": org.id, "role": r})
        users[r] = u

    insight = Insight(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        type="PERFORMANCE",
        severity="INFO",
        title="Test Insight",
        description="Description",
        evidence={},
        status="ACTIVE",
    )
    db_session.add(insight)
    db_session.commit()

    return {"org": org, "tokens": tokens, "insight": insight}


def test_viewer_role_restrictions(client: TestClient, auth_roles_fixture):
    headers = {
        "Authorization": f"Bearer {auth_roles_fixture['tokens']['VIEWER']}",
        "X-Organization-Id": auth_roles_fixture["org"].id,
    }

    # Allowed for VIEWER
    assert client.get("/api/v1/analytics/overview", headers=headers).status_code == 200
    assert client.get("/api/v1/analytics/tasks", headers=headers).status_code == 200
    assert client.get("/api/v1/analytics/employees", headers=headers).status_code == 200
    assert client.get("/api/v1/analytics/workflows", headers=headers).status_code == 200

    # Blocked for VIEWER
    assert client.get("/api/v1/analytics/safety", headers=headers).status_code == 403
    assert client.get("/api/v1/analytics/usage", headers=headers).status_code == 403
    assert client.get("/api/v1/analytics/export?category=overview", headers=headers).status_code == 403

    insight_id = auth_roles_fixture["insight"].id
    assert client.patch(f"/api/v1/analytics/insights/{insight_id}", json={"status": "DISMISSED"}, headers=headers).status_code == 403


def test_member_role_restrictions(client: TestClient, auth_roles_fixture):
    headers = {
        "Authorization": f"Bearer {auth_roles_fixture['tokens']['MEMBER']}",
        "X-Organization-Id": auth_roles_fixture["org"].id,
    }

    # Allowed for MEMBER
    assert client.get("/api/v1/analytics/overview", headers=headers).status_code == 200
    assert client.get("/api/v1/analytics/tools", headers=headers).status_code == 200
    assert client.get("/api/v1/analytics/connectors", headers=headers).status_code == 200
    assert client.get("/api/v1/analytics/memory", headers=headers).status_code == 200
    assert client.get("/api/v1/analytics/reliability", headers=headers).status_code == 200
    assert client.get("/api/v1/analytics/export?category=overview", headers=headers).status_code == 200

    # Blocked for MEMBER (Sensitive security/usage)
    assert client.get("/api/v1/analytics/safety", headers=headers).status_code == 403
    assert client.get("/api/v1/analytics/usage", headers=headers).status_code == 403
    assert client.get("/api/v1/analytics/export?category=safety", headers=headers).status_code == 403


def test_admin_and_owner_full_access(client: TestClient, auth_roles_fixture):
    for role in ["ADMIN", "OWNER"]:
        headers = {
            "Authorization": f"Bearer {auth_roles_fixture['tokens'][role]}",
            "X-Organization-Id": auth_roles_fixture["org"].id,
        }
        assert client.get("/api/v1/analytics/safety", headers=headers).status_code == 200
        assert client.get("/api/v1/analytics/usage", headers=headers).status_code == 200
        assert client.get("/api/v1/analytics/export?category=safety", headers=headers).status_code == 200

        insight_id = auth_roles_fixture["insight"].id
        patch_res = client.patch(
            f"/api/v1/analytics/insights/{insight_id}",
            json={"status": "ACKNOWLEDGED"},
            headers=headers,
        )
        assert patch_res.status_code == 200
        assert patch_res.json()["status"] == "ACKNOWLEDGED"

