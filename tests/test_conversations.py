import pytest
from fastapi.testclient import TestClient


def test_create_conversation_for_active_employee(client: TestClient):
    """Verify creating a conversation for an active employee."""
    emp_res = client.post(
        "/api/v1/employees",
        json={
            "name": "Chat Agent",
            "role": "Consultant",
            "responsibilities": "Advisory",
            "system_instructions": "Give advice.",
        },
    )
    emp_id = emp_res.json()["id"]

    conv_res = client.post(f"/api/v1/employees/{emp_id}/conversations")
    assert conv_res.status_code == 201
    conv_data = conv_res.json()
    assert conv_data["employee_id"] == emp_id
    assert "id" in conv_data
    assert "created_at" in conv_data


def test_create_conversation_rejects_archived_employee(client: TestClient):
    """Verify archived employee cannot start new conversations."""
    emp_res = client.post(
        "/api/v1/employees",
        json={
            "name": "Archived Chat Agent",
            "role": "Consultant",
            "responsibilities": "Advisory",
            "system_instructions": "Give advice.",
        },
    )
    emp_id = emp_res.json()["id"]

    # Archive employee
    client.delete(f"/api/v1/employees/{emp_id}")

    # Attempt to create conversation
    conv_res = client.post(f"/api/v1/employees/{emp_id}/conversations")
    assert conv_res.status_code == 400
    assert "archived" in conv_res.json()["detail"].lower()


def test_create_conversation_non_existent_employee(client: TestClient):
    """Verify 404 for non-existent employee."""
    conv_res = client.post("/api/v1/employees/00000000-0000-0000-0000-000000000000/conversations")
    assert conv_res.status_code == 404


def test_list_and_get_conversations(client: TestClient):
    """Verify listing and retrieving conversations."""
    emp_res = client.post(
        "/api/v1/employees",
        json={
            "name": "Multi Conv Agent",
            "role": "Researcher",
            "responsibilities": "Research",
            "system_instructions": "Investigate.",
        },
    )
    emp_id = emp_res.json()["id"]

    conv1 = client.post(f"/api/v1/employees/{emp_id}/conversations").json()
    conv2 = client.post(f"/api/v1/employees/{emp_id}/conversations").json()

    # List
    list_res = client.get(f"/api/v1/employees/{emp_id}/conversations")
    assert list_res.status_code == 200
    list_data = list_res.json()
    assert len(list_data) == 2
    assert any(c["id"] == conv1["id"] for c in list_data)
    assert any(c["id"] == conv2["id"] for c in list_data)

    # Get by ID
    get_res = client.get(f"/api/v1/conversations/{conv1['id']}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == conv1["id"]
