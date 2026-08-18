"""Tests for support ticket and product feedback creation with secret scrubbing."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.feedback import SupportTicket, ProductFeedback
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token


def test_support_ticket_creation_and_secret_redaction(db_session: Session, client: TestClient):
    """Tests creating a support ticket and verifying that accidental API keys/passwords are sanitized."""
    user = User(email="supp_user@example.com", password_hash=get_password_hash("Pass123!"), display_name="Support User", status="ACTIVE")
    org = Organization(name="Support Org", slug="support-org")
    db_session.add_all([user, org])
    db_session.commit()
    membership = Membership(user_id=user.id, organization_id=org.id, role="OWNER")
    db_session.add(membership)
    db_session.commit()

    token = create_access_token({"sub": user.id, "email": user.email})
    headers = {"Authorization": f"Bearer {token}", "X-Organization-Id": org.id}

    # Submit ticket containing accidental secret key
    res = client.post(
        "/api/v1/support/tickets",
        json={
            "category": "TECHNICAL",
            "subject": "Issue with key sk-abcdef1234567890abcdef1234567890",
            "message": "When I configure the assistant with sk-11223344556677889900aabbccddeeff it fails with timeout.",
            "priority": "HIGH",
        },
        headers=headers,
    )
    assert res.status_code == 201
    ticket = res.json()
    assert "sk-" not in ticket["message"]
    assert "[REDACTED_SECRET]" in ticket["message"]
    assert "[REDACTED_SECRET]" in ticket["subject"]

    # List tickets
    res = client.get("/api/v1/support/tickets", headers=headers)
    assert res.status_code == 200
    assert len(res.json()["tickets"]) == 1


def test_product_feedback_submission(db_session: Session, client: TestClient):
    """Tests submitting product feedback."""
    user = User(email="fb_user@example.com", password_hash=get_password_hash("Pass123!"), display_name="Feedback User", status="ACTIVE")
    org = Organization(name="Feedback Org", slug="feedback-org")
    db_session.add_all([user, org])
    db_session.commit()
    membership = Membership(user_id=user.id, organization_id=org.id, role="OWNER")
    db_session.add(membership)
    db_session.commit()

    token = create_access_token({"sub": user.id, "email": user.email})
    headers = {"Authorization": f"Bearer {token}", "X-Organization-Id": org.id}

    res = client.post(
        "/api/v1/support/feedback",
        json={
            "category": "USABILITY",
            "rating": 5,
            "comment": "The new onboarding wizard and employee templates are fantastic!",
            "page_url": "/onboarding",
        },
        headers=headers,
    )
    assert res.status_code == 201
    data = res.json()
    assert data["feedback"]["rating"] == 5
