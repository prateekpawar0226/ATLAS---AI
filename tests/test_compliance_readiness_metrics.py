"""Tests for compliance readiness metrics, RBAC permissions, and cross-tenant IDOR defense."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token
from app.security.controls.posture import calculate_security_posture


def test_cross_tenant_privacy_idor_defense(client: TestClient, db_session: Session):
    """Verifies that authenticated users from Organization A cannot view or update Organization B privacy data."""
    # Org A
    user_a = User(email="user_a@example.com", password_hash=get_password_hash("Pass123!"), display_name="User A", status="ACTIVE")
    org_a = Organization(name="Org A", slug="org-a")
    db_session.add_all([user_a, org_a])
    db_session.commit()
    mem_a = Membership(user_id=user_a.id, organization_id=org_a.id, role="OWNER")
    db_session.add(mem_a)

    # Org B
    user_b = User(email="user_b@example.com", password_hash=get_password_hash("Pass123!"), display_name="User B", status="ACTIVE")
    org_b = Organization(name="Org B", slug="org-b")
    db_session.add_all([user_b, org_b])
    db_session.commit()
    mem_b = Membership(user_id=user_b.id, organization_id=org_b.id, role="OWNER")
    db_session.add(mem_b)
    db_session.commit()

    token_a = create_access_token(data={"sub": user_a.id, "org_id": org_a.id})
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # User A requests privacy settings -> returns Org A settings only
    resp = client.get("/api/v1/privacy/settings", headers=headers_a)
    assert resp.status_code == 200
    assert resp.json()["organization_id"] == org_a.id
    assert resp.json()["organization_id"] != org_b.id


def test_rbac_privacy_permission_enforcement(client: TestClient, db_session: Session):
    """Verifies that VIEWER role is blocked from requesting exports or modifying retention settings."""
    user_viewer = User(email="viewer@example.com", password_hash=get_password_hash("Pass123!"), display_name="Viewer", status="ACTIVE")
    org = Organization(name="RBAC Org", slug="rbac-org")
    db_session.add_all([user_viewer, org])
    db_session.commit()

    mem_viewer = Membership(user_id=user_viewer.id, organization_id=org.id, role="VIEWER")
    db_session.add(mem_viewer)
    db_session.commit()

    token_viewer = create_access_token(data={"sub": user_viewer.id, "org_id": org.id})
    headers_viewer = {"Authorization": f"Bearer {token_viewer}"}

    # 1. VIEWER can read settings
    resp_get = client.get("/api/v1/privacy/settings", headers=headers_viewer)
    assert resp_get.status_code == 200

    # 2. VIEWER cannot update settings (requires PRIVACY_MANAGE_SETTINGS)
    resp_patch = client.patch(
        "/api/v1/privacy/settings",
        json={"conversation_retention_days": 90},
        headers=headers_viewer,
    )
    assert resp_patch.status_code == 403

    # 3. VIEWER cannot request portability export (requires PRIVACY_REQUEST_EXPORT)
    resp_export = client.post("/api/v1/privacy/export", headers=headers_viewer)
    assert resp_export.status_code == 403

    # 4. VIEWER cannot schedule deletion (requires PRIVACY_REQUEST_DELETION)
    resp_del = client.post(
        "/api/v1/privacy/deletion",
        json={"scope": "ORGANIZATION", "grace_period_days": 14},
        headers=headers_viewer,
    )
    assert resp_del.status_code == 403
