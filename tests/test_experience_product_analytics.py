"""Tests for privacy-preserving product analytics and milestone activation metrics."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.employee import Employee
from app.models.task import Task
from app.models.document import Document
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token
from app.experience.onboarding_service import OnboardingService


def test_product_analytics_activation_metrics(db_session: Session, client: TestClient):
    """Tests product activation scoring and milestone calculation without exposing raw customer messages."""
    user = User(email="metrics_owner@example.com", password_hash=get_password_hash("Pass123!"), display_name="Metrics Owner", status="ACTIVE")
    org = Organization(name="Metrics Org", slug="metrics-org")
    db_session.add_all([user, org])
    db_session.commit()
    membership = Membership(user_id=user.id, organization_id=org.id, role="OWNER")
    db_session.add(membership)
    db_session.commit()

    # Complete onboarding
    OnboardingService.save_step_progress(db=db_session, user_id=user.id, organization_id=org.id, step_number=10)
    OnboardingService.complete_onboarding(db=db_session, user_id=user.id, organization_id=org.id)

    # Add 1 employee, 1 document, 1 completed task
    emp = Employee(name="Aria", role="HR Specialist", responsibilities="Policy assistance", system_instructions="Helpful", organization_id=org.id)
    db_session.add(emp)
    db_session.commit()

    doc = Document(
        filename="Handbook.pdf",
        original_filename="Handbook.pdf",
        mime_type="application/pdf",
        file_size=1024,
        checksum="abc1234",
        employee_id=emp.id,
        organization_id=org.id,
    )
    task = Task(title="Onboarding Checklist", description="Create checklist", status="COMPLETED", employee_id=emp.id, organization_id=org.id)
    db_session.add_all([doc, task])
    db_session.commit()

    token = create_access_token({"sub": user.id, "email": user.email})
    headers = {"Authorization": f"Bearer {token}", "X-Organization-Id": org.id}

    res = client.get("/api/v1/product-analytics/overview", headers=headers)
    assert res.status_code == 200
    metrics = res.json()

    assert metrics["organization_id"] == org.id
    assert metrics["onboarding_completion_rate"] == 100.0
    assert metrics["total_employees"] == 1
    assert metrics["completed_tasks"] == 1
    assert metrics["total_documents"] == 1
    assert metrics["activation_score"] >= 75.0
    assert metrics["features_activated"]["ai_employees"] is True
    assert metrics["features_activated"]["company_knowledge"] is True
    assert metrics["features_activated"]["autonomous_tasks"] is True
    assert "privacy_guarantee" in metrics
