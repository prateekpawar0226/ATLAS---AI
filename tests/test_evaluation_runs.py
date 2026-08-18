from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.gateway.base import AIResponse
from app.gateway.gateway import AIGateway
from app.services.evaluation_service import evaluation_service
from tests.conftest import MockAIProvider


def test_evaluation_run_execution_and_metrics(client: TestClient, db_session: Session, mock_ai_provider: MockAIProvider):
    """Verify executing an evaluation run via API triggers case execution and persists aggregate quality metrics."""
    mock_ai_provider.responses_queue = [
        AIResponse(content="All employees receive 24 paid vacation days as part of annual leave.", tool_calls=[])
    ]

    # Trigger evaluation run
    res = client.post("/api/v1/evaluations/runs", json={"dataset_name": "synthetic_v1"})
    assert res.status_code == 201
    run_data = res.json()

    assert run_data["status"] == "completed"
    assert run_data["total_cases"] >= 12
    assert "metrics" in run_data
    assert "fact_coverage" in run_data["metrics"]
    assert "hit_at_k" in run_data["metrics"]
    assert "tool_selection_accuracy" in run_data["metrics"]

    run_id = run_data["id"]

    # 1. List runs
    runs_res = client.get("/api/v1/evaluations/runs")
    assert runs_res.status_code == 200
    assert runs_res.json()["total_runs"] >= 1

    # 2. Get specific run
    single_run = client.get(f"/api/v1/evaluations/runs/{run_id}")
    assert single_run.status_code == 200
    assert single_run.json()["id"] == run_id

    # 3. Get results for run
    results_res = client.get(f"/api/v1/evaluations/runs/{run_id}/results")
    assert results_res.status_code == 200
    results_data = results_res.json()
    assert results_data["total_results"] >= 12
    first_result = results_data["results"][0]
    assert "question" in first_result
    assert "actual_answer" in first_result
    assert "metrics" in first_result
    assert "passed" in first_result

    # 4. Get latest metrics
    latest_metrics = client.get("/api/v1/evaluations/metrics")
    assert latest_metrics.status_code == 200
    metrics_data = latest_metrics.json()
    assert metrics_data["has_run"] is True
    assert metrics_data["run_id"] == run_id
