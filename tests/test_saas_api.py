"""Full REST API integration tests for Phase 12 SaaS Control Plane endpoints."""

import uuid
import pytest
from fastapi.testclient import TestClient
from app.models.organization import Organization
from app.models.user import User
from app.models.membership import Membership
from app.auth.tokens import TokenService
from app.saas.service import SaaSService


@pytest.fixture
def saas_api_env(db_session):
    org = Organization(id=str(uuid.uuid4()), name="SaaS API Org", slug="saas-api-org")
    owner_user = User(
        id=str(uuid.uuid4()),
        email="saas_owner@example.com",
        password_hash="hash",
        display_name="SaaS Owner",
        status="ACTIVE",
    )
    viewer_user = User(
        id=str(uuid.uuid4()),
        email="saas_viewer@example.com",
        password_hash="hash",
        display_name="SaaS Viewer",
        status="ACTIVE",
    )
    db_session.add_all([org, owner_user, viewer_user])
    db_session.commit()

    mem_owner = Membership(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        user_id=owner_user.id,
        role="OWNER",
        status="ACTIVE",
    )
    mem_viewer = Membership(
        id=str(uuid.uuid4()),
        organization_id=org.id,
        user_id=viewer_user.id,
        role="VIEWER",
        status="ACTIVE",
    )
    db_session.add_all([mem_owner, mem_viewer])
    db_session.commit()

    owner_token = TokenService.create_access_token(owner_user.id, extra_claims={"org_id": org.id, "role": "OWNER"})
    viewer_token = TokenService.create_access_token(viewer_user.id, extra_claims={"org_id": org.id, "role": "VIEWER"})

    return {
        "org": org,
        "owner": owner_user,
        "viewer": viewer_user,
        "owner_token": owner_token,
        "viewer_token": viewer_token,
    }


def test_saas_api_endpoints(client: TestClient, saas_api_env):
    """Test standard SaaS control plane endpoints."""
    headers = {"Authorization": f"Bearer {saas_api_env['owner_token']}"}

    # 1. GET /api/v1/saas/plans
    r = client.get("/api/v1/saas/plans", headers=headers)
    assert r.status_code == 200
    data = r.json()
    assert data["total"] >= 5

    # 2. GET /api/v1/saas/plan
    r = client.get("/api/v1/saas/plan", headers=headers)
    assert r.status_code == 200
    plan_data = r.json()
    assert plan_data["plan_code"] == "STARTER"

    # 3. GET /api/v1/saas/entitlements
    r = client.get("/api/v1/saas/entitlements", headers=headers)
    assert r.status_code == 200
    ent_data = r.json()
    assert "entitlements" in ent_data

    # 4. GET /api/v1/saas/quotas
    r = client.get("/api/v1/saas/quotas", headers=headers)
    assert r.status_code == 200
    quota_data = r.json()
    assert len(quota_data["quota_meters"]) > 0

    # 5. GET /api/v1/saas/usage
    r = client.get("/api/v1/saas/usage", headers=headers)
    assert r.status_code == 200

    # 6. GET /api/v1/saas/features
    r = client.get("/api/v1/saas/features", headers=headers)
    assert r.status_code == 200
    feat_data = r.json()
    assert "features" in feat_data

    # 7. POST /api/v1/saas/plan/select (Upgrade to PROFESSIONAL)
    r = client.post("/api/v1/saas/plan/select", json={"plan_code": "PROFESSIONAL"}, headers=headers)
    assert r.status_code == 200
    upgraded_data = r.json()
    assert upgraded_data["plan_code"] == "PROFESSIONAL"

    # 8. POST /api/v1/saas/overrides
    r = client.post(
        "/api/v1/saas/overrides",
        json={"quota_overrides": {"MAX_AI_EMPLOYEES": {"limit": 100, "period": "LIFETIME", "enforcement": "BLOCK"}}},
        headers=headers,
    )
    assert r.status_code == 200

    # 9. POST /api/v1/saas/status
    r = client.post("/api/v1/saas/status", json={"status": "TRIAL"}, headers=headers)
    assert r.status_code == 200
    assert r.json()["status"] == "TRIAL"

    # 10. GET /api/v1/saas/audit
    r = client.get("/api/v1/saas/audit", headers=headers)
    assert r.status_code == 200
    assert r.json()["total"] >= 1


def test_saas_api_rbac_enforcement(client: TestClient, saas_api_env):
    """Verify viewer cannot execute management endpoints (select plan, set overrides)."""
    viewer_headers = {"Authorization": f"Bearer {saas_api_env['viewer_token']}"}

    # Viewer can read plan
    r = client.get("/api/v1/saas/plan", headers=viewer_headers)
    assert r.status_code == 200

    # Viewer CANNOT select plan -> 403 Forbidden
    r = client.post("/api/v1/saas/plan/select", json={"plan_code": "ENTERPRISE"}, headers=viewer_headers)
    assert r.status_code == 403

    # Viewer CANNOT set overrides -> 403 Forbidden
    r = client.post("/api/v1/saas/overrides", json={"quota_overrides": {}}, headers=viewer_headers)
    assert r.status_code == 403
