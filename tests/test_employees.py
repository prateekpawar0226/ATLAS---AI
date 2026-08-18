import pytest
from fastapi.testclient import TestClient


def test_create_employee_success(client: TestClient):
    """Verify creating a valid AI Employee returns 201 and correct fields."""
    payload = {
        "name": "Atlas HR",
        "role": "HR Specialist",
        "responsibilities": "Policy lookup and onboarding",
        "system_instructions": "Answer HR questions professionally.",
    }
    response = client.post("/api/v1/employees", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Atlas HR"
    assert data["role"] == "HR Specialist"
    assert data["status"] == "active"
    assert "id" in data
    assert "created_at" in data


def test_create_employee_validation_failures(client: TestClient):
    """Verify validation rejects empty strings or missing fields."""
    # Missing fields
    res1 = client.post("/api/v1/employees", json={"name": "Incomplete"})
    assert res1.status_code == 422

    # Whitespace only name
    res2 = client.post(
        "/api/v1/employees",
        json={
            "name": "   ",
            "role": "HR Specialist",
            "responsibilities": "Policy lookup",
            "system_instructions": "Guidelines",
        },
    )
    assert res2.status_code == 422


def test_list_and_filter_employees(client: TestClient):
    """Verify listing employees and filtering by status."""
    # Create active employee
    res_active = client.post(
        "/api/v1/employees",
        json={
            "name": "Active Agent",
            "role": "DevOps",
            "responsibilities": "Deployments",
            "system_instructions": "Ensure zero downtime.",
        },
    )
    emp_id = res_active.json()["id"]

    # Create and archive another employee
    res_archived = client.post(
        "/api/v1/employees",
        json={
            "name": "Archived Agent",
            "role": "QA",
            "responsibilities": "Testing",
            "system_instructions": "Find bugs.",
        },
    )
    arch_id = res_archived.json()["id"]
    client.delete(f"/api/v1/employees/{arch_id}")

    # List all
    res_all = client.get("/api/v1/employees")
    assert res_all.status_code == 200
    all_data = res_all.json()
    assert any(e["id"] == emp_id for e in all_data)
    assert any(e["id"] == arch_id for e in all_data)

    # Filter active
    res_active_only = client.get("/api/v1/employees?status=active")
    assert res_active_only.status_code == 200
    active_data = res_active_only.json()
    assert all(e["status"] == "active" for e in active_data)

    # Filter archived
    res_arch_only = client.get("/api/v1/employees?status=archived")
    assert res_arch_only.status_code == 200
    arch_data = res_arch_only.json()
    assert all(e["status"] == "archived" for e in arch_data)


def test_get_employee_by_id(client: TestClient):
    """Verify getting an existing employee by ID and 404 for non-existent."""
    create_res = client.post(
        "/api/v1/employees",
        json={
            "name": "Target Agent",
            "role": "Security Analyst",
            "responsibilities": "Vulnerability scanning",
            "system_instructions": "Identify risks.",
        },
    )
    emp_id = create_res.json()["id"]

    # Existing
    get_res = client.get(f"/api/v1/employees/{emp_id}")
    assert get_res.status_code == 200
    assert get_res.json()["name"] == "Target Agent"

    # Non-existent
    bad_res = client.get("/api/v1/employees/00000000-0000-0000-0000-000000000000")
    assert bad_res.status_code == 404


def test_update_employee(client: TestClient):
    """Verify updating employee fields."""
    create_res = client.post(
        "/api/v1/employees",
        json={
            "name": "Original Name",
            "role": "Original Role",
            "responsibilities": "Original Resp",
            "system_instructions": "Original Instr",
        },
    )
    emp_id = create_res.json()["id"]

    patch_res = client.patch(
        f"/api/v1/employees/{emp_id}",
        json={"name": "Updated Name", "role": "Updated Role"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["name"] == "Updated Name"
    assert patch_res.json()["role"] == "Updated Role"
    assert patch_res.json()["responsibilities"] == "Original Resp"


def test_archive_employee(client: TestClient):
    """Verify archiving an employee changes status to 'archived'."""
    create_res = client.post(
        "/api/v1/employees",
        json={
            "name": "To Archive",
            "role": "Support",
            "responsibilities": "Helpdesk",
            "system_instructions": "Answer tickets.",
        },
    )
    emp_id = create_res.json()["id"]

    delete_res = client.delete(f"/api/v1/employees/{emp_id}")
    assert delete_res.status_code == 200
    assert delete_res.json()["status"] == "archived"

    # Verify status in get
    get_res = client.get(f"/api/v1/employees/{emp_id}")
    assert get_res.json()["status"] == "archived"
