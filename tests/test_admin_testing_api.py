"""Tests for Admin & Test Studio Endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    return TestClient(app)


def test_admin_stats(client):
    """Test getting dataset statistics."""
    response = client.get("/api/v1/admin/stats")
    assert response.status_code == 200
    data = response.json()
    assert "organizations" in data
    assert "employees" in data
    assert "documents" in data
    assert "tasks" in data
    assert "connectors" in data
    assert "timestamp" in data


def test_admin_seed_dataset(client):
    """Test 1-click seeding of synthetic enterprise dataset."""
    response = client.post("/api/v1/admin/seed", json={"dataset_type": "enterprise_demo"})
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert data["dataset_type"] == "enterprise_demo"
    assert "created_counts" in data
    assert data["created_counts"]["employees"] >= 0


def test_admin_test_connector_normal(client):
    """Test connector diagnostics in normal 200 OK mode."""
    response = client.post(
        "/api/v1/admin/test-connector",
        json={
            "connector_type": "google_drive",
            "action": "list_documents",
            "payload": {"query": "strategy", "limit": 5},
            "simulate_condition": "NORMAL_200",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "PASS"
    assert data["http_status"] == 200
    assert "latency_ms" in data
    assert "response" in data
    assert data["audit_recorded"] is True


def test_admin_test_connector_simulated_error(client):
    """Test connector diagnostics with simulated 429 rate limit."""
    response = client.post(
        "/api/v1/admin/test-connector",
        json={
            "connector_type": "slack",
            "action": "post_message",
            "payload": {"channel_id": "C1001", "content": "Hello test"},
            "simulate_condition": "RATE_LIMIT_429",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["http_status"] == 429
    assert data["status"] == "EXPECTED_ERROR"
    assert "RateLimit" in data["error_class"]


def test_admin_test_connector_post_message(client):
    """Test Slack post message diagnostic."""
    response = client.post(
        "/api/v1/admin/test-connector",
        json={
            "connector_type": "slack",
            "action": "post_message",
            "payload": {"channel_id": "C1001", "content": "Test notification from admin"},
            "simulate_condition": "NORMAL_200",
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "PASS"
    assert data["response"]["status"] == "DELIVERED"


def test_admin_run_single_system_test(client):
    """Test running individual subsystem tests."""
    test_ids = [
        "ai_gateway",
        "employee_reasoning",
        "tool_execution",
        "rag_semantic_search",
        "task_hitl_governance",
        "workflow_engine",
        "scheduler_cron",
        "guardrails_defense",
        "memory_recall",
        "multi_tenant_isolation",
    ]
    for tid in test_ids:
        response = client.post("/api/v1/admin/run-test", json={"test_id": tid})
        assert response.status_code == 200
        data = response.json()
        assert data["test_id"] == tid
        assert data["status"] == "PASS"
        assert len(data["steps"]) >= 1


def test_admin_run_all_system_tests(client):
    """Test batch execution of all 10 smoke tests."""
    response = client.post("/api/v1/admin/run-all-tests")
    assert response.status_code == 200
    data = response.json()
    assert data["total_tests"] == 10
    assert data["passed_tests"] == 10
    assert data["failed_tests"] == 0
    assert data["overall_status"] == "PASS"
    assert data["score_percentage"] == 100.0
    assert len(data["test_results"]) == 10


def test_admin_deployment_config(client):
    """Test retrieving free deployment configuration blueprints."""
    response = client.get("/api/v1/admin/deployment-config")
    assert response.status_code == 200
    data = response.json()
    assert "supported_free_platforms" in data
    assert "zero_cost_ai_modes" in data
    assert "recommended_production_env" in data
    assert len(data["supported_free_platforms"]) >= 4
