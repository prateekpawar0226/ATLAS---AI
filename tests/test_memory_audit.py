from app.services.memory_service import MemoryService
from app.models.memory import MemoryAuditLog


def test_memory_lifecycle_audit_logging(db_session, sample_employee):
    """Verify all lifecycle events (CREATED, ACCESSED, UPDATED, ARCHIVED, DELETED) are audited."""
    # 1. CREATED
    mem = MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="Manager approval is needed for cloud infrastructure changes.",
    )

    logs = db_session.query(MemoryAuditLog).filter(MemoryAuditLog.memory_id == mem.id).all()
    assert len(logs) == 1
    assert logs[0].action == "CREATED"

    # 2. ACCESSED
    MemoryService.search_memories(
        db=db_session,
        employee_id=sample_employee.id,
        query="infrastructure changes",
    )
    logs = db_session.query(MemoryAuditLog).filter(MemoryAuditLog.memory_id == mem.id).all()
    actions = [l.action for l in logs]
    assert "ACCESSED" in actions

    # 3. UPDATED
    MemoryService.update_memory(
        db=db_session,
        memory_id=mem.id,
        importance=0.9,
    )
    logs = db_session.query(MemoryAuditLog).filter(MemoryAuditLog.memory_id == mem.id).all()
    actions = [l.action for l in logs]
    assert "UPDATED" in actions

    # 4. ARCHIVED
    MemoryService.update_memory(
        db=db_session,
        memory_id=mem.id,
        status_update="ARCHIVED",
    )
    logs = db_session.query(MemoryAuditLog).filter(MemoryAuditLog.memory_id == mem.id).all()
    actions = [l.action for l in logs]
    assert "ARCHIVED" in actions

    # 5. DELETED
    MemoryService.delete_memory(
        db=db_session,
        memory_id=mem.id,
    )
    logs = db_session.query(MemoryAuditLog).filter(MemoryAuditLog.memory_id == mem.id).all()
    actions = [l.action for l in logs]
    assert "DELETED" in actions
