"""Tests for unified global search accuracy and multi-tenant isolation."""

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


def test_global_search_tenant_isolation(db_session: Session, client: TestClient):
    """Tests that search strictly isolates resources belonging to Organization A from Organization B."""
    # Org A (Tenant A)
    user_a = User(email="user_a@example.com", password_hash=get_password_hash("Pass123!"), display_name="User A", status="ACTIVE")
    org_a = Organization(name="Tenant Alpha", slug="tenant-alpha")
    db_session.add_all([user_a, org_a])
    db_session.commit()
    mem_a = Membership(user_id=user_a.id, organization_id=org_a.id, role="OWNER")
    emp_a = Employee(name="SecretAlphaBot", role="Security Guard", responsibilities="Protect Alpha secrets", system_instructions="Alpha", organization_id=org_a.id)
    db_session.add_all([mem_a, emp_a])
    db_session.commit()

    task_a = Task(title="Alpha Migration Plan", description="Migrate internal databases", employee_id=emp_a.id, organization_id=org_a.id)
    doc_a = Document(
        filename="Alpha_Handbook.pdf",
        original_filename="Alpha_Handbook.pdf",
        mime_type="application/pdf",
        file_size=1024,
        checksum="abc1234",
        employee_id=emp_a.id,
        organization_id=org_a.id,
    )
    db_session.add_all([task_a, doc_a])

    # Org B (Tenant B)
    user_b = User(email="user_b@example.com", password_hash=get_password_hash("Pass123!"), display_name="User B", status="ACTIVE")
    org_b = Organization(name="Tenant Beta", slug="tenant-beta")
    db_session.add_all([user_b, org_b])
    db_session.commit()
    mem_b = Membership(user_id=user_b.id, organization_id=org_b.id, role="OWNER")
    emp_b = Employee(name="BetaSupportBot", role="Customer Support", responsibilities="Assist beta customers", system_instructions="Beta", organization_id=org_b.id)
    db_session.add_all([mem_b, emp_b])
    db_session.commit()

    task_b = Task(title="Beta Support Runbook", description="Handle beta customer issues", employee_id=emp_b.id, organization_id=org_b.id)
    db_session.add(task_b)
    db_session.commit()

    token_b = create_access_token({"sub": user_b.id, "email": user_b.email})
    headers_b = {"Authorization": f"Bearer {token_b}", "X-Organization-Id": org_b.id}

    # User B searches for "Alpha" keyword
    res = client.get("/api/v1/search?q=Alpha", headers=headers_b)
    assert res.status_code == 200
    data = res.json()
    assert data["total_results"] == 0
    assert len(data["results"]) == 0  # Zero leaks of Org A data

    # User B searches for "Beta" keyword
    res = client.get("/api/v1/search?q=Beta", headers=headers_b)
    assert res.status_code == 200
    data = res.json()
    assert data["total_results"] >= 2
    types = [r["type"] for r in data["results"]]
    assert "EMPLOYEE" in types
    assert "TASK" in types
