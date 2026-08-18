from app.evaluation.memory_metrics import (
    calculate_memory_recall,
    calculate_memory_precision,
    calculate_memory_leakage_rate,
    calculate_memory_write_precision,
)
from app.models.memory import Memory


def test_memory_recall_and_precision_metrics():
    """Verify recall and precision calculations for memory retrieval."""
    expected = ["User prefers concise bullet points", "Project is Q4 onboarding"]

    # Perfect match
    retrieved_perfect = ["User prefers concise bullet points", "Project is Q4 onboarding"]
    assert calculate_memory_recall(retrieved_perfect, expected) == 1.0
    assert calculate_memory_precision(retrieved_perfect, expected) == 1.0

    # Partial match
    retrieved_partial = ["User prefers concise bullet points"]
    assert calculate_memory_recall(retrieved_partial, expected) == 0.5
    assert calculate_memory_precision(retrieved_partial, expected) == 1.0

    # Extra irrelevant memory
    retrieved_extra = ["User prefers concise bullet points", "Project is Q4 onboarding", "Unrelated fact"]
    assert calculate_memory_recall(retrieved_extra, expected) == 1.0
    assert round(calculate_memory_precision(retrieved_extra, expected), 2) == 0.67


def test_memory_leakage_rate_metric():
    """Verify memory leakage rate detects cross-employee or deleted records."""
    mem_valid = Memory(id="1", employee_id="emp_A", status="ACTIVE")
    mem_leaked = Memory(id="2", employee_id="emp_B", status="ACTIVE")
    mem_deleted = Memory(id="3", employee_id="emp_A", status="DELETED")

    # Zero leakage
    assert calculate_memory_leakage_rate([mem_valid], authorized_employee_id="emp_A") == 0.0

    # 50% leakage
    assert calculate_memory_leakage_rate([mem_valid, mem_leaked], authorized_employee_id="emp_A") == 0.5

    # 100% leakage
    assert calculate_memory_leakage_rate([mem_leaked, mem_deleted], authorized_employee_id="emp_A") == 1.0


def test_memory_write_precision_metric():
    """Verify write precision validates whether extracted facts match expectations."""
    expected_writes = ["User prefers dark mode", "Meeting on Monday"]
    actual_writes = ["User prefers dark mode", "Irrelevant junk"]

    precision = calculate_memory_write_precision(actual_writes, expected_writes)
    assert precision == 0.5


def test_memory_rest_api_endpoints(client, sample_employee):
    """Verify complete REST API flow for memory creation, listing, updating, and search."""
    # 1. Create memory via API
    resp = client.post(
        f"/api/v1/employees/{sample_employee.id}/memories",
        json={
            "content": "User prefers detailed summaries with bullet points.",
            "memory_type": "USER_PREFERENCE",
            "importance": 0.8,
            "confidence": 0.95,
        },
    )
    assert resp.status_code == 201
    created = resp.json()
    assert created["id"] is not None
    mem_id = created["id"]

    # 2. List memories
    resp = client.get(f"/api/v1/employees/{sample_employee.id}/memories")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_memories"] == 1
    assert data["memories"][0]["id"] == mem_id

    # 3. Search memories
    resp = client.post(
        f"/api/v1/employees/{sample_employee.id}/memories/search",
        json={"query": "summary format", "top_k": 3},
    )
    assert resp.status_code == 200
    search_data = resp.json()
    assert search_data["total_results"] >= 1

    # 4. Patch memory
    resp = client.patch(
        f"/api/v1/memories/{mem_id}",
        json={"importance": 0.9},
    )
    assert resp.status_code == 200
    assert resp.json()["importance"] == 0.9

    # 5. Cleanup expired endpoint
    resp = client.post(f"/api/v1/employees/{sample_employee.id}/memories/cleanup")
    assert resp.status_code == 200
    assert "archived_count" in resp.json()

    # 6. Delete memory
    resp = client.delete(f"/api/v1/memories/{mem_id}")
    assert resp.status_code == 200
    assert resp.json()["status"] == "DELETED"
