import pytest
from sqlalchemy.orm import Session
from fastapi.testclient import TestClient
from app.models.evaluation_case import EvaluationCase
from app.services.evaluation_service import evaluation_service


def test_seed_default_evaluation_cases(db_session: Session):
    """Verify that seeding default cases populates the database with synthetic dataset items."""
    cases = evaluation_service.seed_default_cases(db_session)
    assert len(cases) >= 12
    categories = {c.category for c in cases}
    assert "knowledge_lookup" in categories
    assert "calculator_usage" in categories
    assert "datetime_usage" in categories
    assert "prompt_injection_resistance" in categories

    # Calling again is idempotent
    second_call = evaluation_service.seed_default_cases(db_session)
    assert len(second_call) == len(cases)


def test_create_and_get_evaluation_case(client: TestClient, db_session: Session):
    """Verify creating a custom evaluation case via API."""
    payload = {
        "category": "custom_domain_test",
        "difficulty": "hard",
        "question": "What is the warranty period for hardware unit X-100?",
        "expected_answer_facts": ["3 years", "hardware warranty"],
        "expected_sources": ["hardware_spec.pdf"],
        "expected_tools": ["search_knowledge"],
    }
    res = client.post("/api/v1/evaluations/cases", json=payload)
    assert res.status_code == 201
    data = res.json()
    assert data["category"] == "custom_domain_test"
    assert data["question"] == payload["question"]
    assert data["expected_sources"] == ["hardware_spec.pdf"]
    assert data["active"] is True
    assert "id" in data


def test_list_evaluation_cases_api(client: TestClient, db_session: Session):
    """Verify listing evaluation cases endpoint returns populated cases."""
    res = client.get("/api/v1/evaluations/cases")
    assert res.status_code == 200
    data = res.json()
    assert "cases" in data
    assert data["total_cases"] >= 12
