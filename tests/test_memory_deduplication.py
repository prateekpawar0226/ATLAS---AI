from app.memory.consolidation import normalize_memory_content, are_memories_duplicate
from app.services.memory_service import MemoryService
from app.models.memory import Memory


def test_normalization_and_similarity():
    """Verify text normalization removes punctuation and collapses whitespace."""
    t1 = "User prefers concise, bullet-point responses."
    t2 = "user prefers concise bullet point responses"
    assert normalize_memory_content(t1) == normalize_memory_content(t2)
    assert are_memories_duplicate(t1, t2) is True


def test_exact_and_normalized_deduplication_in_service(db_session, sample_employee):
    """Verify that adding an identical or normalized memory updates the existing one."""
    mem1 = MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="User prefers morning standup meetings at 9:00 AM.",
        confidence=0.90,
    )

    initial_id = mem1.id

    # Add near-identical memory
    mem2 = MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="user prefers morning standup meetings at 9 00 am",
        confidence=0.95,
    )

    # Must be consolidated into the same record ID
    assert mem2.id == initial_id
    assert mem2.confidence == 0.95

    # Confirm total active memories is 1
    total = db_session.query(Memory).filter(Memory.employee_id == sample_employee.id).count()
    assert total == 1


def test_distinct_memories_are_preserved(db_session, sample_employee):
    """Verify different memories are saved as distinct entities."""
    mem1 = MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="User prefers concise responses.",
    )
    mem2 = MemoryService.create_memory(
        db=db_session,
        employee_id=sample_employee.id,
        content="Current project is preparing the Q4 onboarding workflow.",
    )

    assert mem1.id != mem2.id
    total = db_session.query(Memory).filter(Memory.employee_id == sample_employee.id).count()
    assert total == 2
