"""Unit and integration tests for security threat model and asset classifications."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.security.threat_model.classification import (
    DataSensitivity,
    ASSET_INVENTORY,
    THREAT_MODEL,
)
from app.auth.password import get_password_hash
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.auth.tokens import create_access_token


def test_asset_inventory_classification():
    """Verifies that all technical assets have assigned sensitivity classifications."""
    assert len(ASSET_INVENTORY) >= 10
    for asset_key, details in ASSET_INVENTORY.items():
        assert "name" in details
        assert "classification" in details
        assert isinstance(details["classification"], DataSensitivity)
        assert "storage" in details
        assert "handling" in details


def test_threat_model_actors_and_mitigations():
    """Verifies that all 10 core threat actors and mitigations are cataloged."""
    assert len(THREAT_MODEL) == 10
    for threat in THREAT_MODEL:
        assert "actor" in threat
        assert "attack_surface" in threat
        assert "scenario" in threat
        assert threat["likelihood"] in ["HIGH", "MEDIUM", "LOW"]
        assert threat["impact"] in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
        assert len(threat["mitigations"]) > 0
        assert "residual_risk" in threat


def test_get_threat_model_endpoint(client: TestClient, db_session: Session):
    """Tests the GET /api/v1/security/threat-model endpoint."""
    user = User(
        email="threat_admin@example.com",
        password_hash=get_password_hash("StrongPassword123!"),
        display_name="Threat Admin",
        status="ACTIVE",
    )
    org = Organization(name="Threat Org", slug="threat-org")
    db_session.add_all([user, org])
    db_session.commit()

    membership = Membership(user_id=user.id, organization_id=org.id, role="ADMIN")
    db_session.add(membership)
    db_session.commit()

    token = create_access_token(data={"sub": user.id, "org_id": org.id})
    headers = {"Authorization": f"Bearer {token}"}

    response = client.get("/api/v1/security/threat-model", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert "assets" in data
    assert "threats" in data
    assert len(data["threats"]) == 10
