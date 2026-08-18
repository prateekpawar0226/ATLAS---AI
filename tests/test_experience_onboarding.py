"""Tests for onboarding progression, state persistence, template listing, and completion."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.onboarding import OnboardingProgress, ProductMilestone
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token
from app.experience.onboarding_service import OnboardingService
from app.experience.templates import STARTER_EMPLOYEE_TEMPLATES


def test_onboarding_state_progression_and_persistence(db_session: Session, client: TestClient):
    """Tests that onboarding step progression persists and increments correctly."""
    user = User(
        email="onboard_user@example.com",
        password_hash=get_password_hash("Password123!"),
        display_name="Onboarding User",
        status="ACTIVE",
    )
    org = Organization(name="Onboard Org", slug="onboard-org")
    db_session.add_all([user, org])
    db_session.commit()

    membership = Membership(user_id=user.id, organization_id=org.id, role="OWNER")
    db_session.add(membership)
    db_session.commit()

    token = create_access_token({"sub": user.id, "email": user.email})
    headers = {"Authorization": f"Bearer {token}", "X-Organization-Id": org.id}

    # 1. Get initial state
    res = client.get("/api/v1/onboarding/state", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["current_step"] == 1
    assert data["is_completed"] is False
    assert data["completed_steps"] == []

    # 2. Save step 1 (Welcome / Org)
    res = client.post(
        "/api/v1/onboarding/step",
        json={"step_number": 1, "step_data": {"org_name": "Onboard Org"}},
        headers=headers,
    )
    assert res.status_code == 200
    assert res.json()["current_step"] == 2
    assert 1 in res.json()["completed_steps"]

    # 3. Save step 2 (Use Case Selection)
    res = client.post(
        "/api/v1/onboarding/step",
        json={"step_number": 2, "use_case": "HR_SPECIALIST"},
        headers=headers,
    )
    assert res.status_code == 200
    assert res.json()["selected_use_case"] == "HR_SPECIALIST"
    assert res.json()["current_step"] == 3

    # 4. Skip step 3
    res = client.post(
        "/api/v1/onboarding/skip",
        json={"step_number": 3},
        headers=headers,
    )
    assert res.status_code == 200
    assert res.json()["current_step"] == 4

    # 5. Complete onboarding
    res = client.post("/api/v1/onboarding/complete", headers=headers)
    assert res.status_code == 200
    assert res.json()["is_completed"] is True
    assert res.json()["completed_at"] is not None

    # Check milestone recorded in database
    milestone = (
        db_session.query(ProductMilestone)
        .filter(ProductMilestone.organization_id == org.id, ProductMilestone.milestone_key == "ONBOARDING_COMPLETED")
        .first()
    )
    assert milestone is not None


def test_starter_employee_templates_endpoint(client: TestClient, db_session: Session):
    """Tests retrieval of predefined AI employee templates."""
    user = User(
        email="template_user@example.com",
        password_hash=get_password_hash("Password123!"),
        display_name="Template User",
        status="ACTIVE",
    )
    db_session.add(user)
    db_session.commit()

    token = create_access_token({"sub": user.id, "email": user.email})
    headers = {"Authorization": f"Bearer {token}"}

    res = client.get("/api/v1/onboarding/templates", headers=headers)
    assert res.status_code == 200
    templates = res.json()["templates"]
    assert len(templates) >= 8
    keys = [t["key"] for t in templates]
    assert "HR_SPECIALIST" in keys
    assert "CUSTOMER_SUPPORT" in keys
    assert "RESEARCH_ANALYST" in keys
