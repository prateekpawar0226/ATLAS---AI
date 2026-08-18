import pytest
from fastapi.testclient import TestClient
from app.rag.vector_store.sql_vector_store import SQLVectorStore
from app.models.document_chunk import DocumentChunk
from app.models.document import Document
from app.models.employee import Employee


def test_sql_vector_store_cosine_similarity():
    """Verify cosine similarity calculation."""
    store = SQLVectorStore()
    vec_a = [1.0, 0.0, 0.0]
    vec_b = [1.0, 0.0, 0.0]
    vec_c = [0.0, 1.0, 0.0]

    assert store._cosine_similarity(vec_a, vec_b) == pytest.approx(1.0)
    assert store._cosine_similarity(vec_a, vec_c) == pytest.approx(0.0)


def test_employee_scoped_retrieval_and_isolation(client: TestClient):
    """Verify semantic search returns relevant chunks and strictly isolates by employee."""
    # 1. Create Employee A (HR)
    emp_a = client.post(
        "/api/v1/employees",
        json={
            "name": "HR Specialist",
            "role": "HR",
            "responsibilities": "Leave policies",
            "system_instructions": "Be helpful.",
        },
    ).json()

    # 2. Create Employee B (DevOps)
    emp_b = client.post(
        "/api/v1/employees",
        json={
            "name": "DevOps Engineer",
            "role": "DevOps",
            "responsibilities": "Kubernetes and CI",
            "system_instructions": "Be technical.",
        },
    ).json()

    # 3. Upload HR Document to Employee A
    hr_doc_content = b"Full-time employees receive 20 days of paid annual leave."
    files = {"file": ("leave_policy.txt", hr_doc_content, "text/plain")}
    res_a = client.post(f"/api/v1/employees/{emp_a['id']}/knowledge/documents", files=files)
    assert res_a.status_code == 201

    # 4. Search Employee A's knowledge
    search_a = client.get(
        f"/api/v1/employees/{emp_a['id']}/knowledge/search?query=annual leave&top_k=2&min_similarity=0.1"
    )
    assert search_a.status_code == 200
    data_a = search_a.json()
    assert data_a["total_results"] > 0
    assert "paid annual leave" in data_a["results"][0]["content"]

    # 5. Search Employee B's knowledge with identical query (MUST BE EMPTY)
    search_b = client.get(
        f"/api/v1/employees/{emp_b['id']}/knowledge/search?query=annual leave&top_k=2&min_similarity=0.1"
    )
    assert search_b.status_code == 200
    data_b = search_b.json()
    assert data_b["total_results"] == 0
    assert len(data_b["results"]) == 0
