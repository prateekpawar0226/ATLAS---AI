import pytest
from fastapi.testclient import TestClient
from tests.test_extractors import make_sample_pdf


def test_upload_pdf_document(client: TestClient):
    """Verify uploading a PDF document triggers processing and reaches 'ready' status."""
    emp = client.post(
        "/api/v1/employees",
        json={
            "name": "Doc Reader",
            "role": "Analyst",
            "responsibilities": "Document analysis",
            "system_instructions": "Review documents.",
        },
    ).json()

    pdf_bytes = make_sample_pdf("ATLAS Enterprise Security Guide")
    files = {"file": ("security_guide.pdf", pdf_bytes, "application/pdf")}

    res = client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=files)
    assert res.status_code == 201
    data = res.json()
    assert data["employee_id"] == emp["id"]
    assert data["original_filename"] == "security_guide.pdf"
    assert data["status"] == "ready"
    assert data["chunk_count"] > 0
    assert data["file_size"] == len(pdf_bytes)


def test_upload_txt_and_markdown_documents(client: TestClient):
    """Verify uploading plain text and markdown documents."""
    emp = client.post(
        "/api/v1/employees",
        json={
            "name": "Note Reader",
            "role": "Assistant",
            "responsibilities": "Notes",
            "system_instructions": "Helpful.",
        },
    ).json()

    # TXT
    txt_files = {"file": ("notes.txt", b"Server maintenance scheduled for Sunday at midnight.", "text/plain")}
    res_txt = client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=txt_files)
    assert res_txt.status_code == 201
    assert res_txt.json()["status"] == "ready"

    # Markdown
    md_files = {"file": ("guide.md", b"# Onboarding\nWelcome to ATLAS OS.", "text/markdown")}
    res_md = client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=md_files)
    assert res_md.status_code == 201
    assert res_md.json()["status"] == "ready"


def test_upload_validation_errors(client: TestClient):
    """Verify file format, size, duplicate checksum, and employee status validations."""
    emp = client.post(
        "/api/v1/employees",
        json={
            "name": "Validating Employee",
            "role": "Validator",
            "responsibilities": "Testing",
            "system_instructions": "Test.",
        },
    ).json()

    # 1. Unsupported extension (.exe)
    bad_files = {"file": ("script.exe", b"binary content", "application/octet-stream")}
    res_bad = client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=bad_files)
    assert res_bad.status_code == 400
    assert "Unsupported file format" in res_bad.json()["detail"]

    # 2. Oversized file (simulated with large byte array > 10MB)
    large_bytes = b"0" * (11 * 1024 * 1024)
    oversized_files = {"file": ("huge.txt", large_bytes, "text/plain")}
    res_large = client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=oversized_files)
    assert res_large.status_code == 413

    # 3. Duplicate checksum upload
    doc_bytes = b"Unique content for duplicate testing."
    files1 = {"file": ("doc1.txt", doc_bytes, "text/plain")}
    files2 = {"file": ("doc2_copy.txt", doc_bytes, "text/plain")}

    res1 = client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=files1)
    assert res1.status_code == 201

    res2 = client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=files2)
    assert res2.status_code == 409
    assert "already exists" in res2.json()["detail"]

    # 4. Upload to non-existent employee
    res_missing = client.post(
        "/api/v1/employees/00000000-0000-0000-0000-000000000000/knowledge/documents",
        files={"file": ("test.txt", b"some text", "text/plain")},
    )
    assert res_missing.status_code == 404

    # 5. Upload to archived employee
    client.delete(f"/api/v1/employees/{emp['id']}")
    res_archived = client.post(
        f"/api/v1/employees/{emp['id']}/knowledge/documents",
        files={"file": ("test2.txt", b"other text", "text/plain")},
    )
    assert res_archived.status_code == 400


def test_list_get_and_delete_documents(client: TestClient):
    """Verify listing, retrieving, and deleting documents for an employee."""
    emp = client.post(
        "/api/v1/employees",
        json={
            "name": "CRUD Employee",
            "role": "Manager",
            "responsibilities": "Management",
            "system_instructions": "Manage.",
        },
    ).json()

    files = {"file": ("doc_to_delete.txt", b"Temporary knowledge document.", "text/plain")}
    upload_res = client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=files)
    doc_id = upload_res.json()["id"]

    # List
    list_res = client.get(f"/api/v1/employees/{emp['id']}/knowledge/documents")
    assert list_res.status_code == 200
    assert len(list_res.json()) == 1

    # Get by ID
    get_res = client.get(f"/api/v1/employees/{emp['id']}/knowledge/documents/{doc_id}")
    assert get_res.status_code == 200
    assert get_res.json()["id"] == doc_id

    # Delete
    del_res = client.delete(f"/api/v1/employees/{emp['id']}/knowledge/documents/{doc_id}")
    assert del_res.status_code == 200

    # Verify deleted
    list_after = client.get(f"/api/v1/employees/{emp['id']}/knowledge/documents")
    assert len(list_after.json()) == 0
