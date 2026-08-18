"""Tests for security incident tracking, finding reviews, and risk acceptance."""

import pytest
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.security import SecurityIncident, SecurityReview, RiskAcceptance
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token
from app.security.incidents.service import SecurityIncidentService, SecurityReviewService


def test_security_incident_lifecycle(db_session: Session):
    """Verifies security incident creation, containment status updates, and resolution."""
    incident = SecurityIncidentService.create_incident(
        db=db_session,
        category="CONNECTOR",
        severity="HIGH",
        summary="Upstream OAuth token refresh failed unexpectedly",
        details={"connector_type": "google_drive"},
    )
    assert incident.id is not None
    assert incident.status == "DETECTED"

    # Move to CONTAINED
    updated = SecurityIncidentService.update_incident_status(
        db=db_session,
        incident_id=incident.id,
        status="CONTAINED",
    )
    assert updated.status == "CONTAINED"

    # Close incident
    closed = SecurityIncidentService.update_incident_status(
        db=db_session,
        incident_id=incident.id,
        status="CLOSED",
    )
    assert closed.status == "CLOSED"
    assert closed.resolved_at is not None


def test_security_review_and_risk_acceptance(client: TestClient, db_session: Session):
    """Verifies security review findings and explicit authorized risk acceptance."""
    user = User(
        email="sec_lead@example.com",
        password_hash=get_password_hash("StrongPassword123!"),
        display_name="Sec Lead",
        status="ACTIVE",
    )
    org = Organization(name="Sec Org", slug="sec-org")
    db_session.add_all([user, org])
    db_session.commit()

    membership = Membership(user_id=user.id, organization_id=org.id, role="OWNER")
    db_session.add(membership)
    db_session.commit()

    token = create_access_token(data={"sub": user.id, "org_id": org.id})
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Create a security review finding
    review = SecurityReviewService.create_review(
        db=db_session,
        title="Legacy Connector Timeout Configuration",
        severity="MEDIUM",
        affected_component="connectors",
        organization_id=org.id,
        mitigation_plan="Upgrade network timeout threshold from 15s to 30s in next release",
    )

    # 2. Accept the risk via API
    expires_at = datetime.now(timezone.utc) + timedelta(days=90)
    resp_accept = client.post(
        f"/api/v1/security/reviews/{review.id}/accept-risk",
        json={
            "risk_description": "Temporary 15s timeout may cause transient failures under heavy load",
            "justification": "Approved for 90-day grace period pending upstream connector migration",
            "expires_at": expires_at.isoformat(),
        },
        headers=headers,
    )
    assert resp_accept.status_code == 200
    risk_data = resp_accept.json()
    assert risk_data["status"] == "ACTIVE"
    assert risk_data["review_id"] == review.id

    # 3. Verify the review status is now ACCEPTED_RISK
    db_session.refresh(review)
    assert review.status == "ACCEPTED_RISK"
