import pytest
from fastapi import HTTPException
from app.services.memory_service import MemoryService
from app.models.employee import Employee


def test_api_key_and_password_rejection_in_service(db_session, sample_employee):
    """Verify storing API keys or passwords in memory raises a security error."""
    secret_payloads = [
        "Remember that my API key is sk-1234567890abcdef1234567890abcdef",
        "Save password = SuperSecretDBPassword123!",
        "Keep in mind Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.token123",
    ]

    for sec in secret_payloads:
        with pytest.raises(HTTPException) as exc_info:
            MemoryService.create_memory(
                db=db_session,
                employee_id=sample_employee.id,
                content=sec,
            )
        assert exc_info.value.status_code == 400
        assert "Security policy violation" in exc_info.value.detail


def test_cross_employee_access_restriction(db_session, sample_employee):
    """Verify accessing a memory record with mismatched employee ID raises 404."""
    # Create memory for employee 1
    mem = MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="Employee 1 private preference.",
    )

    # Create employee 2
    emp2 = Employee(
        name="Employee Two",
        role="Finance Specialist",
        responsibilities="Accounting",
        system_instructions="Be thorough",
        status="active",
    )
    db_session.add(emp2)
    db_session.commit()
    db_session.refresh(emp2)

    # Attempt to retrieve employee 1's memory under employee 2's context
    with pytest.raises(HTTPException) as exc_info:
        MemoryService.get_memory(db=db_session, memory_id=mem.id, employee_id=emp2.id)
    assert exc_info.value.status_code == 404
