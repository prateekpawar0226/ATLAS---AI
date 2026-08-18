"""Unit and integration tests for security controls and technical posture scoring."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.security import SecurityControl
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token
from app.security.controls.registry import seed_default_security_controls
from app.security.controls.posture import calculate_security_posture


def test_seed_default_security_controls(db_session: Session):
    """Verifies that default technical security controls are seeded idempotently."""
    count_1 = seed_default_security_controls(db_session)
    assert count_1 >= 25

    # Second run should insert 0 new controls
    count_2 = seed_default_security_controls(db_session)
    assert count_2 == 0


def test_calculate_security_posture(db_session: Session):
    """Verifies the calculation of the Technical Security Posture Score."""
    posture = calculate_security_posture(db_session)
    assert posture["title"] == "ATLAS Technical Security Posture Score"
    assert 0.0 <= posture["posture_score"] <= 100.0
    assert posture["controls_summary"]["total"] >= 25
    assert posture["controls_summary"]["implemented"] > 0
    assert "IDENTITY" in posture["category_breakdown"]
    assert "DATA_PROTECTION" in posture["category_breakdown"]
    assert "Does NOT constitute formal" in posture["notice"]


def test_security_controls_api_endpoints(client: TestClient, db_session: Session):
    """Tests the security posture and controls REST API endpoints."""
    user = User(
        email="posture_admin@example.com",
        password_hash=get_password_hash("StrongPassword123!"),
        display_name="Posture Admin",
        status="ACTIVE",
    )
    org = Organization(name="Posture Org", slug="posture-org")
    db_session.add_all([user, org])
    db_session.commit()

    membership = Membership(user_id=user.id, organization_id=org.id, role="ADMIN")
    db_session.add(membership)
    db_session.commit()

    token = create_access_token(data={"sub": user.id, "org_id": org.id})
    headers = {"Authorization": f"Bearer {token}"}

    # 1. GET /api/v1/security/posture
    resp_posture = client.get("/api/v1/security/posture", headers=headers)
    assert resp_posture.status_code == 200
    p_data = resp_posture.json()
    assert "posture_score" in p_data
    assert p_data["posture_score"] > 80.0

    # 2. GET /api/v1/security/controls
    resp_controls = client.get("/api/v1/security/controls", headers=headers)
    assert resp_controls.status_code == 200
    controls_list = resp_controls.json()
    assert len(controls_list) >= 25

    # 3. PATCH /api/v1/security/controls/ID-01
    resp_patch = client.patch(
        "/api/v1/security/controls/ID-01",
        json={"evidence_reference": "verified_by_phase14_test"},
        headers=headers,
    )
    assert resp_patch.status_code == 200
    assert resp_patch.json()["evidence_reference"] == "verified_by_phase14_test"
