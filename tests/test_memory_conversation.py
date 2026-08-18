from app.services.conversation_service import ConversationService
from app.services.memory_service import MemoryService
from app.models.memory import Memory


def test_conversation_explicit_memory_creation_and_injection(db_session, sample_employee, mock_provider, ai_gateway):
    """Verify explicit memory creation during a conversation and subsequent injection in follow-up turn."""
    # 1. Create conversation
    conv = ConversationService.create_conversation(db=db_session, employee_id=sample_employee.id)

    # 2. Turn 1: User asks to remember a preference
    mock_provider.default_response = "I will remember that you prefer concise bullet points."
    ConversationService.send_message(
        db=db_session,
        conversation_id=conv.id,
        content="Please remember that I prefer responses in concise bullet points.",
        ai_gateway=ai_gateway,
    )

    # Confirm memory was created in DB
    memories = db_session.query(Memory).filter(Memory.employee_id == sample_employee.id).all()
    assert len(memories) >= 1
    assert any("bullet points" in m.content for m in memories)

    # 3. Turn 2: Subsequent user query
    mock_provider.default_response = "Here are the key points:\n- Point 1\n- Point 2"
    ConversationService.send_message(
        db=db_session,
        conversation_id=conv.id,
        content="Summarize the onboarding steps.",
        ai_gateway=ai_gateway,
    )

    # Verify that the mock provider's last received system instruction included the learned memory
    last_system_prompt = mock_provider.last_system_instruction
    assert "Learned Employee Memory" in last_system_prompt
    assert "bullet points" in last_system_prompt


def test_irrelevant_memory_not_injected_excessively(db_session, sample_employee):
    """Verify build_system_instruction only includes passed memories without fabrication."""
    prompt_without_mem = ConversationService.build_system_instruction(
        employee=sample_employee,
        retrieved_chunks=None,
        retrieved_memories=None,
    )
    assert "Learned Employee Memory" not in prompt_without_mem

    mem = Memory(
        id="test-1",
        employee_id=sample_employee.id,
        memory_type="TASK_CONTEXT",
        content="Working on annual financial audit.",
    )
    prompt_with_mem = ConversationService.build_system_instruction(
        employee=sample_employee,
        retrieved_chunks=None,
        retrieved_memories=[mem],
    )
    assert "Learned Employee Memory" in prompt_with_mem
    assert "annual financial audit" in prompt_with_mem
