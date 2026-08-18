import pytest
from fastapi.testclient import TestClient


def test_send_message_flow_and_persistence(client: TestClient, mock_provider):
    """Verify sending a message persists user msg, calls AI Gateway, and persists assistant reply."""
    mock_provider.default_response = "Hello! I am your AI HR Specialist."

    # 1. Create employee & conversation
    emp_res = client.post(
        "/api/v1/employees",
        json={
            "name": "HR Pro",
            "role": "HR Specialist",
            "responsibilities": "Benefits and PTO",
            "system_instructions": "Be concise.",
        },
    )
    emp_id = emp_res.json()["id"]
    conv_id = client.post(f"/api/v1/employees/{emp_id}/conversations").json()["id"]

    # 2. Send message
    msg_res = client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        json={"content": "What is the company PTO policy?"},
    )
    assert msg_res.status_code == 200
    data = msg_res.json()

    assert "user_message" in data
    assert data["user_message"]["role"] == "user"
    assert data["user_message"]["content"] == "What is the company PTO policy?"
    assert data["user_message"]["conversation_id"] == conv_id

    assert "assistant_message" in data
    assert data["assistant_message"]["role"] == "assistant"
    assert data["assistant_message"]["content"] == "Hello! I am your AI HR Specialist."
    assert data["assistant_message"]["conversation_id"] == conv_id

    # 3. Verify retrieval of conversation messages history
    history_res = client.get(f"/api/v1/conversations/{conv_id}/messages")
    assert history_res.status_code == 200
    history = history_res.json()
    assert len(history) == 2
    assert history[0]["role"] == "user"
    assert history[1]["role"] == "assistant"


def test_send_empty_message_rejected(client: TestClient):
    """Verify empty or whitespace messages are rejected with 422."""
    emp_res = client.post(
        "/api/v1/employees",
        json={
            "name": "Validator Agent",
            "role": "Reviewer",
            "responsibilities": "Code Review",
            "system_instructions": "Review code.",
        },
    )
    emp_id = emp_res.json()["id"]
    conv_id = client.post(f"/api/v1/employees/{emp_id}/conversations").json()["id"]

    res_empty = client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        json={"content": "    "},
    )
    assert res_empty.status_code == 422


def test_send_message_provider_failure_preserves_user_message(client: TestClient, mock_provider):
    """Verify that when AI Gateway fails, the user message is still persisted in DB."""
    mock_provider.should_fail = True

    emp_res = client.post(
        "/api/v1/employees",
        json={
            "name": "Fault Tolerant Agent",
            "role": "Engineer",
            "responsibilities": "Operations",
            "system_instructions": "Handle faults.",
        },
    )
    emp_id = emp_res.json()["id"]
    conv_id = client.post(f"/api/v1/employees/{emp_id}/conversations").json()["id"]

    send_res = client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        json={"content": "Important user message that must not be lost"},
    )
    assert send_res.status_code == 502

    # Verify user message was preserved in database history
    history_res = client.get(f"/api/v1/conversations/{conv_id}/messages")
    assert history_res.status_code == 200
    history = history_res.json()
    assert len(history) == 1
    assert history[0]["content"] == "Important user message that must not be lost"
    assert history[0]["role"] == "user"


def test_send_message_provider_timeout_handled(client: TestClient, mock_provider):
    """Verify that when AI Gateway times out, HTTP 504 is returned."""
    mock_provider.should_timeout = True

    emp_res = client.post(
        "/api/v1/employees",
        json={
            "name": "Timeout Agent",
            "role": "Engineer",
            "responsibilities": "Operations",
            "system_instructions": "Work fast.",
        },
    )
    emp_id = emp_res.json()["id"]
    conv_id = client.post(f"/api/v1/employees/{emp_id}/conversations").json()["id"]

    send_res = client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        json={"content": "Will this timeout?"},
    )
    assert send_res.status_code == 504
