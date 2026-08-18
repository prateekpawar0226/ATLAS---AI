"""Tests for Human Review Queue REST API endpoints."""

from datetime import datetime, timezone, timedelta
import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.models.guardrail import ReviewRequest


@pytest.fixture
def test_employee(db_session: Session) -> Employee:
    emp = Employee(
        name="Review Specialist",
        role="Compliance Officer",
        responsibilities="Review security alerts and audit logs",
        system_instructions="Handle approval queues objectively.",
        status="active",
    )
    db_session.add(emp)
    db_session.commit()
    db_session.refresh(emp)
    return emp


def test_list_and_get_reviews(client: TestClient, db_session: Session, test_employee: Employee):
    """Test listing review requests and getting a single review."""
    review1 = ReviewRequest(
        employee_id=test_employee.id,
        category="HIGH_RISK_TOOL",
        severity="HIGH",
        summary="Execution of financial deduction tool requires authorization.",
        status="PENDING",
    )
    review2 = ReviewRequest(
        employee_id=test_employee.id,
        category="DATA_SENSITIVITY",
        severity="MEDIUM",
        summary="Potential sensitive document reference.",
        status="APPROVED",
    )
    db_session.add_all([review1, review2])
    db_session.commit()

    # List all
    res = client.get("/api/v1/reviews")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 2

    # Filter by status
    res_pending = client.get("/api/v1/reviews?status=PENDING")
    assert res_pending.status_code == 200
    p_data = res_pending.json()
    assert all(r["status"] == "PENDING" for r in p_data["reviews"])

    # Get single
    res_single = client.get(f"/api/v1/reviews/{review1.id}")
    assert res_single.status_code == 200
    assert res_single.json()["id"] == review1.id
    assert res_single.json()["category"] == "HIGH_RISK_TOOL"


def test_approve_review(client: TestClient, db_session: Session, test_employee: Employee):
    """Test approving a pending review request."""
    review = ReviewRequest(
        employee_id=test_employee.id,
        category="PROMPT_INJECTION",
        severity="HIGH",
        summary="User prompt triggered manual review.",
        status="PENDING",
    )
    db_session.add(review)
    db_session.commit()

    res = client.post(
        f"/api/v1/reviews/{review.id}/approve",
        json={"reason": "Verified benign research query.", "reviewer": "admin_alice"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "APPROVED"
    assert data["decision_reason"] == "Verified benign research query."
    assert data["resolved_by"] == "admin_alice"
    assert data["resolved_at"] is not None


def test_reject_review(client: TestClient, db_session: Session, test_employee: Employee):
    """Test rejecting a pending review request."""
    review = ReviewRequest(
        employee_id=test_employee.id,
        category="HIGH_RISK_TOOL",
        severity="CRITICAL",
        summary="Unauthorized external database access attempt.",
        status="PENDING",
    )
    db_session.add(review)
    db_session.commit()

    res = client.post(
        f"/api/v1/reviews/{review.id}/reject",
        json={"reason": "Security policy prohibits foreign DB operations.", "reviewer": "sec_bob"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "REJECTED"
    assert data["decision_reason"] == "Security policy prohibits foreign DB operations."
    assert data["resolved_by"] == "sec_bob"


def test_cannot_reapprove_resolved_review(client: TestClient, db_session: Session, test_employee: Employee):
    """Test that an already resolved review cannot be approved or rejected again."""
    review = ReviewRequest(
        employee_id=test_employee.id,
        category="GENERAL",
        severity="LOW",
        summary="Test already approved",
        status="APPROVED",
    )
    db_session.add(review)
    db_session.commit()

    res = client.post(f"/api/v1/reviews/{review.id}/approve", json={"reason": "Re-approving"})
    assert res.status_code == 400
    assert "Cannot approve" in res.json()["detail"]


def test_review_not_found_404(client: TestClient):
    """Test 404 for non-existent review ID."""
    res = client.get("/api/v1/reviews/non-existent-id")
    assert res.status_code == 404
