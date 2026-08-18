"""Tests for session management, token replay defense, and suspended account lockout."""

import pytest
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.refresh_token import RefreshToken
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token, hash_token


def test_user_session_listing_and_revocation(client: TestClient, db_session: Session):
    """Tests viewing active sessions and self-service session revocation."""
    user = User(
        email="session_user@example.com",
        password_hash=get_password_hash("StrongPassword123!"),
        display_name="Session User",
        status="ACTIVE",
    )
    org = Organization(name="Session Org", slug="session-org")
    db_session.add_all([user, org])
    db_session.commit()

    membership = Membership(user_id=user.id, organization_id=org.id, role="MEMBER")
    db_session.add(membership)
    db_session.commit()

    # Create 2 refresh token sessions
    raw_token_1 = "sample_raw_refresh_token_1"
    raw_token_2 = "sample_raw_refresh_token_2"

    t1 = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(raw_token_1),
        expires_at=datetime.now(timezone.utc) + timedelta(days=30),
        revoked_at=None,
    )
    t2 = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(raw_token_2),
        expires_at=datetime.now(timezone.utc) + timedelta(days=30),
        revoked_at=None,
    )
    db_session.add_all([t1, t2])
    db_session.commit()

    access_token = create_access_token(data={"sub": user.id, "org_id": org.id})
    headers = {"Authorization": f"Bearer {access_token}"}

    # 1. List sessions
    resp_list = client.get("/api/v1/security/sessions", headers=headers)
    assert resp_list.status_code == 200
    sessions = resp_list.json()
    assert len(sessions) >= 2

    # 2. Revoke session 1
    resp_revoke = client.delete(f"/api/v1/security/sessions/{t1.id}", headers=headers)
    assert resp_revoke.status_code == 200
    assert resp_revoke.json()["status"] == "REVOKED"

    # 3. Verify t1 is now marked revoked in DB
    db_session.refresh(t1)
    assert t1.revoked_at is not None

    # 4. Attempting to use revoked refresh token at /api/v1/auth/refresh must fail
    resp_refresh = client.post("/api/v1/auth/refresh", json={"refresh_token": raw_token_1})
    assert resp_refresh.status_code in [400, 401]


def test_suspended_user_rejection(client: TestClient, db_session: Session):
    """Tests that suspended users (is_active=False) are immediately blocked from authenticated routes."""
    user = User(
        email="suspended_user@example.com",
        password_hash=get_password_hash("StrongPassword123!"),
        display_name="Suspended User",
        status="SUSPENDED",  # Suspended
    )
    org = Organization(name="Suspended Org", slug="suspended-org")
    db_session.add_all([user, org])
    db_session.commit()

    membership = Membership(user_id=user.id, organization_id=org.id, role="MEMBER")
    db_session.add(membership)
    db_session.commit()

    token = create_access_token(data={"sub": user.id, "org_id": org.id})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/security/posture", headers=headers)
    assert response.status_code == 403
    assert "suspended" in response.text.lower()
