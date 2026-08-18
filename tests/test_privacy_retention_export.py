"""Tests for privacy retention pruning, customer data portability exports, and deletion requests."""

import pytest
from datetime import datetime, timezone, timedelta
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.employee import Employee
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.memory import Memory
from app.models.privacy import PrivacySetting, DataExportRecord
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token
from app.privacy.service import PrivacyService
from app.privacy.retention import apply_retention_policies
from app.privacy.export import OrganizationDataExportService


def test_retention_policy_pruning(db_session: Session):
    """Tests automatic pruning of expired conversations and soft-deletion of expired memories."""
    org = Organization(name="Retention Org", slug="retention-org")
    emp = Employee(
        name="Retention Assistant",
        role="Assistant",
        responsibilities="Support",
        system_instructions="Helpful",
        organization=org,
    )
    db_session.add_all([org, emp])
    db_session.commit()

    # Configure 30-day retention
    setting = PrivacySetting(
        organization_id=org.id,
        conversation_retention_days=30,
        memory_retention_days=30,
        audit_retention_days=30,
    )
    db_session.add(setting)
    db_session.commit()

    # Create old and new conversation
    old_time = datetime.now(timezone.utc) - timedelta(days=45)
    c_old = Conversation(organization_id=org.id, employee_id=emp.id, updated_at=old_time)
    c_new = Conversation(organization_id=org.id, employee_id=emp.id)
    db_session.add_all([c_old, c_new])

    # Create old and new memory
    m_old = Memory(
        organization_id=org.id,
        employee_id=emp.id,
        content="Old Memory",
        normalized_content="old memory",
        memory_type="TASK_CONTEXT",
        created_at=old_time,
        status="ACTIVE",
    )
    m_new = Memory(
        organization_id=org.id,
        employee_id=emp.id,
        content="New Memory",
        normalized_content="new memory",
        memory_type="TASK_CONTEXT",
        status="ACTIVE",
    )
    db_session.add_all([m_old, m_new])
    db_session.commit()

    # Apply retention
    pruned = apply_retention_policies(db_session, organization_id=org.id)
    assert pruned["conversations_pruned"] >= 1
    assert pruned["memories_pruned"] >= 1

    # Verify old memory is soft-deleted
    db_session.refresh(m_old)
    assert m_old.status == "DELETED"
    db_session.refresh(m_new)
    assert m_new.status == "ACTIVE"


def test_data_portability_export_zero_secrets(db_session: Session):
    """Tests that customer data portability export includes business data and strictly excludes secrets."""
    user = User(
        email="export_owner@example.com",
        password_hash=get_password_hash("SecretPassword123!"),
        display_name="Export Owner",
        status="ACTIVE",
    )
    org = Organization(name="Export Org", slug="export-org")
    db_session.add_all([user, org])
    db_session.commit()

    membership = Membership(user_id=user.id, organization_id=org.id, role="OWNER")
    emp = Employee(
        organization_id=org.id,
        name="Export Assistant",
        role="Analyst",
        responsibilities="Data Analysis",
        system_instructions="Helpful analyst",
    )
    db_session.add_all([membership, emp])
    db_session.commit()

    export_result = OrganizationDataExportService.generate_portability_export(
        db=db_session,
        organization_id=org.id,
        requested_by_user_id=user.id,
    )

    assert export_result["size_bytes"] > 0
    assert len(export_result["sha256"]) == 64
    payload = export_result["payload"]

    # Verify organization and employees are present
    assert payload["organization"]["name"] == "Export Org"
    assert len(payload["employees"]) == 1

    # Verify zero secrets or password hashes in exported string
    raw_json_str = str(payload)
    assert "SecretPassword123!" not in raw_json_str
    assert "password_hash" not in raw_json_str
    assert "token_hash" not in raw_json_str
    assert "connector_credentials" not in raw_json_str


def test_privacy_api_endpoints(client: TestClient, db_session: Session):
    """Tests privacy settings, portability export, and erasure API endpoints."""
    user = User(
        email="privacy_owner@example.com",
        password_hash=get_password_hash("StrongPassword123!"),
        display_name="Privacy Owner",
        status="ACTIVE",
    )
    org = Organization(name="Privacy Org", slug="privacy-org")
    db_session.add_all([user, org])
    db_session.commit()

    membership = Membership(user_id=user.id, organization_id=org.id, role="OWNER")
    db_session.add(membership)
    db_session.commit()

    token = create_access_token(data={"sub": user.id, "org_id": org.id})
    headers = {"Authorization": f"Bearer {token}"}

    # 1. GET /api/v1/privacy/settings
    resp_get = client.get("/api/v1/privacy/settings", headers=headers)
    assert resp_get.status_code == 200
    assert "conversation_retention_days" in resp_get.json()

    # 2. PATCH /api/v1/privacy/settings
    resp_patch = client.patch(
        "/api/v1/privacy/settings",
        json={"conversation_retention_days": 180},
        headers=headers,
    )
    assert resp_patch.status_code == 200
    assert resp_patch.json()["conversation_retention_days"] == 180

    # 3. POST /api/v1/privacy/export
    resp_export = client.post("/api/v1/privacy/export", headers=headers)
    assert resp_export.status_code == 201
    assert "sha256" in resp_export.json()

    # 4. POST /api/v1/privacy/deletion
    resp_del = client.post(
        "/api/v1/privacy/deletion",
        json={"scope": "CONVERSATIONS", "grace_period_days": 7},
        headers=headers,
    )
    assert resp_del.status_code == 201
    assert resp_del.json()["status"] == "REQUESTED"
