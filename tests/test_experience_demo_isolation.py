"""Tests for Demo Mode workspace bundle and customer data isolation."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.organization import Organization
from app.models.employee import Employee


def test_demo_workspace_bundle_isolation(db_session: Session, client: TestClient):
    """Tests that demo bundle returns self-contained synthetic data and never touches real customer tables."""
    # Seed actual customer organization
    real_org = Organization(name="Real Customer Enterprise", slug="real-customer-ent")
    real_emp = Employee(name="Real Confidential Executive", role="Chief Executive", responsibilities="Confidential corporate strategy", system_instructions="Do not leak", organization=real_org)
    db_session.add_all([real_org, real_emp])
    db_session.commit()

    res = client.get("/api/v1/demo/bundle")
    assert res.status_code == 200
    bundle = res.json()

    assert bundle["is_synthetic"] is True
    assert "Acme Global Dynamics (Demo)" in bundle["organization"]["name"]
    assert len(bundle["employees"]) >= 2
    assert len(bundle["documents"]) >= 2
    assert len(bundle["tasks"]) >= 2
    assert len(bundle["connectors"]) >= 2

    # Verify zero real customer data in demo payload
    raw_json = str(bundle)
    assert "Real Customer Enterprise" not in raw_json
    assert "Real Confidential Executive" not in raw_json
