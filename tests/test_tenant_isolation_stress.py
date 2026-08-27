"""Adversarial multi-tenant isolation stress tests across 3 organizations."""

import pytest
import uuid
from sqlalchemy.orm import Session
from app.models.organization import Organization
from app.models.employee import Employee
from app.models.task import Task
from app.models.document import Document
from app.models.memory import Memory
from app.experience.search_service import GlobalSearchService


def test_cross_tenant_isolation_matrix(db_session: Session):
    # 1. Setup 3 Organizations
    org_a = Organization(id=str(uuid.uuid4()), name="Tenant A Corp", slug="tenant-a", status="ACTIVE")
    org_b = Organization(id=str(uuid.uuid4()), name="Tenant B Inc", slug="tenant-b", status="ACTIVE")
    org_c = Organization(id=str(uuid.uuid4()), name="Tenant C Ltd", slug="tenant-c", status="ACTIVE")
    db_session.add_all([org_a, org_b, org_c])
    db_session.flush()

    # 2. Add Employee in Org A
    emp_a = Employee(
        id=str(uuid.uuid4()),
        organization_id=org_a.id,
        name="Employee Alpha",
        role="HR",
        responsibilities="Manage HR and employee relations.",
        system_instructions="You are Employee Alpha.",
        status="active",
    )
    # Add Employee in Org B
    emp_b = Employee(
        id=str(uuid.uuid4()),
        organization_id=org_b.id,
        name="Employee Beta",
        role="Finance",
        responsibilities="Financial auditing and reconciliation.",
        system_instructions="You are Employee Beta.",
        status="active",
    )
    db_session.add_all([emp_a, emp_b])
    db_session.flush()

    # 3. Add Document in Org A attached to emp_a
    doc_a = Document(
        id=str(uuid.uuid4()),
        organization_id=org_a.id,
        employee_id=emp_a.id,
        filename="secret_patent_a.pdf",
        original_filename="secret_patent_a.pdf",
        mime_type="application/pdf",
        file_size=5000,
        checksum="chk_a",
        status="ready",
    )
    # Add Document in Org B attached to emp_b
    doc_b = Document(
        id=str(uuid.uuid4()),
        organization_id=org_b.id,
        employee_id=emp_b.id,
        filename="confidential_roadmap_b.pdf",
        original_filename="confidential_roadmap_b.pdf",
        mime_type="application/pdf",
        file_size=8000,
        checksum="chk_b",
        status="ready",
    )
    db_session.add_all([doc_a, doc_b])

    # 4. Add Task in Org A
    task_a = Task(
        id=str(uuid.uuid4()),
        organization_id=org_a.id,
        employee_id=emp_a.id,
        title="Audit Payroll Q3",
        description="Internal executive payroll review",
        status="PENDING",
        priority="HIGH",
    )
    db_session.add(task_a)
    db_session.commit()

    # 5. Adversarial Search Test from Org B context attempting to find Org A's resources
    search_res_b = GlobalSearchService.search_tenant_resources(
        db=db_session,
        organization_id=org_b.id,
        query="secret",
    )

    # Org B must find 0 results for Org A's patent or payroll
    assert len(search_res_b) == 0

    # Search for "roadmap" in Org B context
    search_roadmap = GlobalSearchService.search_tenant_resources(
        db=db_session,
        organization_id=org_b.id,
        query="roadmap",
    )
    assert len(search_roadmap) == 1
    assert search_roadmap[0]["title"] == "confidential_roadmap_b.pdf"

    # Search for "payroll" from Org C context (empty org)
    search_res_c = GlobalSearchService.search_tenant_resources(
        db=db_session,
        organization_id=org_c.id,
        query="payroll",
    )
    assert len(search_res_c) == 0
