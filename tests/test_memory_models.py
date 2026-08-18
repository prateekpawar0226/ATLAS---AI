import pytest
from datetime import datetime, timezone, timedelta
from app.models.memory import Memory, MemoryAuditLog
from app.models.employee import Employee
from app.memory.base import MemoryType, MemoryStatus, MemorySource
from app.services.memory_service import MemoryService


def test_memory_model_creation_and_attributes(db_session, sample_employee):
    """Test valid creation of a Memory entity and verify all fields."""
    memory = MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="User prefers responses formatted in concise bullet points.",
        memory_type=MemoryType.USER_PREFERENCE,
        confidence=0.95,
        importance=0.8,
        source=MemorySource.EXPLICIT_USER_REQUEST,
        user_scope_id="user_123",
    )

    assert memory.id is not None
    assert memory.employee_id == sample_employee.id
    assert memory.memory_type == "USER_PREFERENCE"
    assert memory.content == "User prefers responses formatted in concise bullet points."
    assert memory.normalized_content == "user prefers responses formatted in concise bullet points"
    assert memory.confidence == 0.95
    assert memory.importance == 0.8
    assert memory.status == "ACTIVE"
    assert memory.user_scope_id == "user_123"
    assert memory.created_at is not None
    assert memory.deleted_at is None


def test_memory_status_transitions(db_session, sample_employee):
    """Test state transitions: ACTIVE -> ARCHIVED -> DELETED."""
    memory = MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="Temporary task context for Q3 sprint planning.",
        memory_type=MemoryType.TASK_CONTEXT,
    )
    assert memory.status == "ACTIVE"

    # Archive
    updated = MemoryService.update_memory(
        db=db_session,
        memory_id=memory.id,
        status_update="ARCHIVED",
    )
    assert updated.status == "ARCHIVED"

    # Delete
    deleted = MemoryService.delete_memory(
        db=db_session,
        memory_id=memory.id,
    )
    assert deleted.status == "DELETED"
    assert deleted.deleted_at is not None


def test_memory_content_validation_and_limits(db_session, sample_employee):
    """Verify that empty content and oversized content are rejected."""
    # Empty content
    with pytest.raises(Exception):
        MemoryService.create_memory(
            db=db_session,
            employee_id=sample_employee.id,
            content="   ",
        )

    # Oversized content (> 1000 chars)
    with pytest.raises(Exception):
        MemoryService.create_memory(
            db=db_session,
            employee_id=sample_employee.id,
            content="a" * 1001,
        )


def test_memory_archived_employee_rejected(db_session, sample_employee):
    """Verify memories cannot be added to an archived employee."""
    sample_employee.status = "archived"
    db_session.commit()

    with pytest.raises(Exception):
        MemoryService.create_memory(
            db=db_session,
            employee_id=sample_employee.id,
            content="Some memory",
        )
