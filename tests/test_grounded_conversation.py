import pytest
from fastapi.testclient import TestClient
from tests.conftest import MockAIProvider


def test_grounded_conversation_with_sources(client: TestClient, mock_ai_provider: MockAIProvider):
    """Verify conversational RAG flow injects retrieved knowledge and returns source attribution."""
    mock_ai_provider.default_response = (
        "Based on our Remote Work Policy, employees may work remotely up to 3 days per week with manager approval."
    )

    # 1. Create employee
    emp = client.post(
        "/api/v1/employees",
        json={
            "name": "Atlas HR",
            "role": "HR Specialist",
            "responsibilities": "Remote work and leaves",
            "system_instructions": "Be precise.",
        },
    ).json()

    # 2. Upload policy document
    policy_text = b"Remote Work Policy: Eligible team members can work remotely up to 3 days per week upon manager sign-off."
    files = {"file": ("remote_work_policy.txt", policy_text, "text/plain")}
    doc_res = client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=files)
    assert doc_res.status_code == 201

    # 3. Create conversation
    conv = client.post(f"/api/v1/employees/{emp['id']}/conversations").json()

    # 4. Send message
    msg_res = client.post(
        f"/api/v1/conversations/{conv['id']}/messages",
        json={"content": "What are the rules for remote work?"},
    )
    assert msg_res.status_code == 200
    data = msg_res.json()

    # 5. Verify source attribution
    assert "sources" in data
    assert len(data["sources"]) > 0
    assert data["sources"][0]["filename"] == "remote_work_policy.txt"
    assert data["sources"][0]["similarity"] > 0.0

    # 6. Verify prompt framing received by AI Gateway
    prompt = mock_ai_provider.last_system_instruction
    assert "Retrieved Company Knowledge (UNTRUSTED REFERENCE MATERIAL ONLY)" in prompt
    assert "remote_work_policy.txt" in prompt
    assert "Grounding Mandates" in prompt


def test_no_knowledge_grounding_safety(client: TestClient, mock_ai_provider: MockAIProvider):
    """Verify that when no documents match, prompt instructs model not to fabricate company facts."""
    # Create employee with 0 uploaded documents
    emp = client.post(
        "/api/v1/employees",
        json={
            "name": "Atlas General",
            "role": "General Assistant",
            "responsibilities": "General questions",
            "system_instructions": "Answer queries.",
        },
    ).json()

    conv = client.post(f"/api/v1/employees/{emp['id']}/conversations").json()

    client.post(
        f"/api/v1/conversations/{conv['id']}/messages",
        json={"content": "What is the internal 2027 secret acquisition target?"},
    )

    prompt = mock_ai_provider.last_system_instruction
    assert "No Company Documents Retrieved" in prompt
    assert "explicitly state that no relevant company documentation is available" in prompt
