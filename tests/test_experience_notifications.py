"""Tests for real event notification generation, listing, and mark-as-read workflows."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token
from app.experience.notification_service import NotificationService


def test_user_notifications_lifecycle(db_session: Session, client: TestClient):
    """Tests notification creation, unread filtering, and mark-as-read endpoints."""
    user = User(email="notify_user@example.com", password_hash=get_password_hash("Pass123!"), display_name="Notify User", status="ACTIVE")
    org = Organization(name="Notify Org", slug="notify-org")
    db_session.add_all([user, org])
    db_session.commit()

    membership = Membership(user_id=user.id, organization_id=org.id, role="OWNER")
    db_session.add(membership)
    db_session.commit()

    # Generate test notifications
    n1 = NotificationService.create_notification(
        db=db_session,
        organization_id=org.id,
        user_id=user.id,
        notification_type="APPROVAL_REQUIRED",
        title="Approval Required: Task Step 2",
        message="Aria requested approval to execute an external data query.",
        link="/tasks?id=123",
    )
    n2 = NotificationService.create_notification(
        db=db_session,
        organization_id=org.id,
        user_id=user.id,
        notification_type="QUOTA_WARNING",
        title="Usage Alert: 80% Quota Reached",
        message="Your organization has used 80% of its monthly AI message allocation.",
        link="/saas",
    )

    token = create_access_token({"sub": user.id, "email": user.email})
    headers = {"Authorization": f"Bearer {token}", "X-Organization-Id": org.id}

    # 1. List notifications
    res = client.get("/api/v1/notifications", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert len(data["notifications"]) == 2
    assert data["unread_count"] == 2

    # 2. Mark n1 as read
    res = client.patch(f"/api/v1/notifications/{n1.id}/read", headers=headers)
    assert res.status_code == 200
    assert res.json()["is_read"] is True

    # 3. Check unread count is now 1
    res = client.get("/api/v1/notifications?unread_only=true", headers=headers)
    assert res.status_code == 200
    assert len(res.json()["notifications"]) == 1

    # 4. Mark all as read
    res = client.post("/api/v1/notifications/mark-all-read", headers=headers)
    assert res.status_code == 200

    res = client.get("/api/v1/notifications?unread_only=true", headers=headers)
    assert res.status_code == 200
    assert len(res.json()["notifications"]) == 0
