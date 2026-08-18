from datetime import datetime, timezone, timedelta
from app.services.memory_service import MemoryService
from app.models.employee import Employee
from app.memory.base import MemoryType, MemoryStatus
from app.memory.retrieval import calculate_recency_factor


def test_relevant_memory_retrieval(db_session, sample_employee):
    """Verify that search_memories returns relevant memories for a related query."""
    MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="Manager approval is required before purchasing software over $500.",
        memory_type=MemoryType.EXPLICIT_MEMORY,
    )
    MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="Office cafeteria serves lunch from 12:00 PM to 2:00 PM.",
        memory_type=MemoryType.TASK_CONTEXT,
    )

    results = MemoryService.search_memories(
        db=db_session,
        employee_id=sample_employee.id,
        query="Do I need manager approval to buy a software license?",
        top_k=5,
    )

    assert len(results) >= 1
    assert "Manager approval is required" in results[0].content


def test_employee_memory_isolation(db_session, sample_employee):
    """Verify memory retrieval strictly isolates memories by employee ID."""
    # Create second employee
    emp2 = Employee(
        name="Employee Two",
        role="Marketing Lead",
        responsibilities="Marketing campaigns",
        system_instructions="Be persuasive",
        status="active",
    )
    db_session.add(emp2)
    db_session.commit()
    db_session.refresh(emp2)

    # Store memory for employee 1
    MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="Confidential Project Alpha release date is September 1st.",
    )

    # Store memory for employee 2
    MemoryService.create_memory(
        db=db_session,
        employee_id=emp2.id,
        content="Marketing campaign Beta budget is $50,000.",
    )

    # Employee 1 search
    emp1_res = MemoryService.search_memories(db=db_session, employee_id=sample_employee.id, query="release date")
    assert all(m.employee_id == sample_employee.id for m in emp1_res)
    assert not any("Beta budget" in m.content for m in emp1_res)

    # Employee 2 search
    emp2_res = MemoryService.search_memories(db=db_session, employee_id=emp2.id, query="budget")
    assert all(m.employee_id == emp2.id for m in emp2_res)
    assert not any("Project Alpha" in m.content for m in emp2_res)


def test_deleted_memory_exclusion(db_session, sample_employee):
    """Verify deleted memories are never returned in search results."""
    mem = MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="User previously preferred weekly summaries.",
    )

    # Verify present before delete
    res_before = MemoryService.search_memories(db=db_session, employee_id=sample_employee.id, query="weekly summaries")
    assert len(res_before) == 1

    # Soft delete
    MemoryService.delete_memory(db=db_session, memory_id=mem.id)

    # Verify excluded after delete
    res_after = MemoryService.search_memories(db=db_session, employee_id=sample_employee.id, query="weekly summaries")
    assert len(res_after) == 0


def test_expired_memory_exclusion(db_session, sample_employee):
    """Verify memories with past expires_at are excluded from retrieval."""
    now = datetime.now(timezone.utc)
    # Memory expired yesterday
    MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="Temporary discount code for summer sale is SUMMER20.",
        expires_at=now - timedelta(days=1),
    )

    results = MemoryService.search_memories(
        db=db_session,
        employee_id=sample_employee.id,
        query="What is the discount code?",
    )
    assert len(results) == 0


def test_recency_factor_calculation():
    """Verify recency weighting discounts older memories."""
    now = datetime.now(timezone.utc)
    factor_now = calculate_recency_factor(now)
    factor_7d = calculate_recency_factor(now - timedelta(days=7))
    factor_30d = calculate_recency_factor(now - timedelta(days=30))

    assert factor_now > factor_7d > factor_30d
    assert 0.95 <= factor_now <= 1.0
    assert 0.45 <= factor_7d <= 0.55
