"""Comprehensive tenant isolation and IDOR security attack test matrix."""

import pytest
from fastapi.testclient import TestClient
from app.auth.password import password_hasher
from app.auth.tokens import token_service
from app.models.employee import Employee
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.memory import Memory
from app.models.task import Task
from app.models.guardrail import GuardrailEvent, ReviewRequest
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.user import User
from app.services.employee_service import EmployeeService
from app.services.conversation_service import ConversationService
from app.services.memory_service import MemoryService
from app.services.task_service import TaskService
from app.services.document_service import DocumentService
from app.services.retrieval_service import retrieval_service
from app.services.guardrail_service import guardrail_service


@pytest.fixture
def multi_tenant_setup(db_session):
    """Sets up two isolated organizations with their respective owners and resources."""
    # User & Org A
    user_a = User(
        email="owner_a@orga.com",
        password_hash=password_hasher.hash_password("PassA123!"),
        display_name="Owner A",
        status="ACTIVE",
    )
    org_a = Organization(name="Organization A", slug="org-a", status="ACTIVE")
    db_session.add_all([user_a, org_a])
    db_session.flush()

    mem_a = Membership(organization_id=org_a.id, user_id=user_a.id, role="OWNER", status="ACTIVE")
    db_session.add(mem_a)

    emp_a = Employee(
        organization_id=org_a.id,
        name="Agent Alpha",
        role="HR Specialist",
        responsibilities="Handle HR queries for Org A",
        system_instructions="Only assist Org A employees.",
        status="active",
    )
    db_session.add(emp_a)
    db_session.flush()

    # User & Org B
    user_b = User(
        email="owner_b@orgb.com",
        password_hash=password_hasher.hash_password("PassB123!"),
        display_name="Owner B",
        status="ACTIVE",
    )
    org_b = Organization(name="Organization B", slug="org-b", status="ACTIVE")
    db_session.add_all([user_b, org_b])
    db_session.flush()

    mem_b = Membership(organization_id=org_b.id, user_id=user_b.id, role="OWNER", status="ACTIVE")
    db_session.add(mem_b)

    emp_b = Employee(
        organization_id=org_b.id,
        name="Agent Beta",
        role="Finance Specialist",
        responsibilities="Handle Finance queries for Org B",
        system_instructions="Only assist Org B employees.",
        status="active",
    )
    db_session.add(emp_b)
    db_session.commit()

    token_a = token_service.create_access_token(user_a.id, {"org_id": org_a.id, "role": "OWNER"})
    token_b = token_service.create_access_token(user_b.id, {"org_id": org_b.id, "role": "OWNER"})

    return {
        "user_a": user_a,
        "org_a": org_a,
        "emp_a": emp_a,
        "token_a": token_a,
        "headers_a": {"Authorization": f"Bearer {token_a}", "X-Organization-Id": org_a.id},
        "user_b": user_b,
        "org_b": org_b,
        "emp_b": emp_b,
        "token_b": token_b,
        "headers_b": {"Authorization": f"Bearer {token_b}", "X-Organization-Id": org_b.id},
    }


def test_employee_tenant_isolation(client: TestClient, multi_tenant_setup, db_session):
    """ATTACK: User A attempts to view or query Employee B in Organization B."""
    setup = multi_tenant_setup
    emp_b_id = setup["emp_b"].id
    org_a_id = setup["org_a"].id

    # Service-level check
    emp_lookup = EmployeeService.get_employee(db_session, employee_id=emp_b_id, organization_id=org_a_id)
    assert emp_lookup is None

    # Listing employees under Org A only returns Org A employees
    employees_a = EmployeeService.list_employees(db_session, organization_id=org_a_id)
    assert all(e.organization_id == org_a_id for e in employees_a)
    assert not any(e.id == emp_b_id for e in employees_a)


def test_conversation_tenant_isolation(client: TestClient, multi_tenant_setup, db_session):
    """ATTACK: User A attempts to create a conversation with Employee B from Organization B."""
    setup = multi_tenant_setup
    emp_b_id = setup["emp_b"].id
    org_a_id = setup["org_a"].id

    # Creating conversation across tenant boundary is blocked
    with pytest.raises(ValueError, match="does not exist or belongs to another organization"):
        ConversationService.create_conversation(
            db=db_session,
            employee_id=emp_b_id,
            organization_id=org_a_id,
            user_id=setup["user_a"].id,
        )


def test_memory_tenant_isolation(client: TestClient, multi_tenant_setup, db_session):
    """ATTACK: User A attempts to retrieve confidential memories belonging to Organization B."""
    setup = multi_tenant_setup
    emp_b_id = setup["emp_b"].id
    org_b_id = setup["org_b"].id
    org_a_id = setup["org_a"].id

    # Create confidential memory in Org B
    mem_b = MemoryService.create_memory(
        db=db_session,
        employee_id=emp_b_id,
        content="Confidential Q4 financial report shows 42% margin",
        organization_id=org_b_id,
    )

    # User A tries to lookup Memory B using Org A scope -> 404
    with pytest.raises(Exception):
        MemoryService.get_memory(db=db_session, memory_id=mem_b.id, organization_id=org_a_id)

    # Listing memories for Org A returns 0
    mems_a = MemoryService.list_memories(db=db_session, employee_id=setup["emp_a"].id, organization_id=org_a_id)
    assert not any(m.id == mem_b.id for m in mems_a)


def test_document_and_rag_tenant_isolation(client: TestClient, multi_tenant_setup, db_session):
    """ATTACK: User A attempts to search or access documents belonging to Organization B."""
    setup = multi_tenant_setup
    emp_b_id = setup["emp_b"].id
    org_b_id = setup["org_b"].id
    org_a_id = setup["org_a"].id

    # Ingest document in Org B
    doc_b = DocumentService.upload_document(
        session=db_session,
        employee_id=emp_b_id,
        filename="confidential_b.txt",
        file_bytes=b"This is secret salary data for Org B executives only.",
        organization_id=org_b_id,
    )

    # User A tries to get Document B with Org A scope -> 404
    with pytest.raises(Exception):
        DocumentService.get_document(
            session=db_session,
            employee_id=emp_b_id,
            document_id=doc_b.id,
            organization_id=org_a_id,
        )

    # User A queries knowledge of Employee B with Org A scope -> 404
    with pytest.raises(Exception):
        retrieval_service.search_knowledge(
            session=db_session,
            employee_id=emp_b_id,
            query_text="salary data",
            organization_id=org_a_id,
        )


def test_task_tenant_isolation(client: TestClient, multi_tenant_setup, db_session):
    """ATTACK: User A attempts to view or execute a Task belonging to Organization B."""
    setup = multi_tenant_setup
    emp_b_id = setup["emp_b"].id
    org_b_id = setup["org_b"].id
    org_a_id = setup["org_a"].id

    # Create task in Org B
    task_b = TaskService.create_task(
        db=db_session,
        employee_id=emp_b_id,
        title="Execute confidential payroll calculation",
        organization_id=org_b_id,
    )

    # User A tries to get Task B under Org A context -> None
    task_lookup = TaskService.get_task(db=db_session, task_id=task_b.id, organization_id=org_a_id)
    assert task_lookup is None


def test_review_and_guardrail_tenant_isolation(client: TestClient, multi_tenant_setup, db_session):
    """ATTACK: User A attempts to view or resolve human review requests from Organization B."""
    setup = multi_tenant_setup
    emp_b_id = setup["emp_b"].id
    org_b_id = setup["org_b"].id
    org_a_id = setup["org_a"].id

    # Create review request in Org B
    review_b = guardrail_service.create_review_request(
        db=db_session,
        employee_id=emp_b_id,
        category="POLICY_VIOLATION",
        summary="Potential compliance violation in Org B",
        organization_id=org_b_id,
    )

    # User A attempts to query Review B under Org A context -> None
    review_lookup = guardrail_service.get_review_request(
        db=db_session,
        review_id=review_b.id,
        organization_id=org_a_id,
    )
    assert review_lookup is None

    # Listing reviews for Org A excludes Org B review
    reviews_a = guardrail_service.list_review_requests(db=db_session, organization_id=org_a_id)
    assert not any(r.id == review_b.id for r in reviews_a)
