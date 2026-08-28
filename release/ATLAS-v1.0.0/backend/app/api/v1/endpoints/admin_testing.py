"""Admin & Interactive Test Studio API Endpoints."""

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.admin_testing_service import AdminTestingService


router = APIRouter(prefix="/admin", tags=["Admin & Test Studio"])


class SeedDatasetRequest(BaseModel):
    dataset_type: str = Field(default="enterprise_demo", description="Type of dataset to seed: enterprise_demo, minimal_smoke, stress_test")


class TestConnectorRequest(BaseModel):
    connector_type: str = Field(default="google_drive", description="Connector integration type")
    action: str = Field(default="list_documents", description="Action to test: list_documents, post_message, list_events, execute_query, trigger_webhook")
    payload: Dict[str, Any] = Field(default_factory=dict, description="Payload data sent to connector action")
    simulate_condition: str = Field(default="NORMAL_200", description="Simulated condition: NORMAL_200, AUTH_ERROR_401, RATE_LIMIT_429, TIMEOUT_504, UNAVAILABLE_503")


class RunSystemTestRequest(BaseModel):
    test_id: str = Field(..., description="Test ID: ai_gateway, employee_reasoning, tool_execution, rag_semantic_search, task_hitl_governance, workflow_engine, scheduler_cron, guardrails_defense, memory_recall, multi_tenant_isolation")
    params: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Optional custom parameters for the test")


@router.get("/stats")
def get_dataset_stats(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Returns real-time database record counts across all core ATLAS modules."""
    return AdminTestingService.get_dataset_stats(db)


@router.post("/seed")
def seed_dataset(
    req: SeedDatasetRequest,
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Seeds synthetic test datasets (enterprise demo, minimal smoke, stress test)."""
    return AdminTestingService.seed_dataset(db, dataset_type=req.dataset_type)


@router.post("/reset")
def reset_database(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Cleans and resets development database records to a clean slate."""
    return AdminTestingService.reset_database(db)


@router.post("/test-connector")
def test_connector(req: TestConnectorRequest) -> Dict[str, Any]:
    """Executes live interactive connector testing with simulated error conditions and payload inspection."""
    return AdminTestingService.test_connector(
        connector_type=req.connector_type,
        action=req.action,
        payload=req.payload,
        simulate_condition=req.simulate_condition,
    )


@router.post("/run-test")
def run_single_system_test(req: RunSystemTestRequest) -> Dict[str, Any]:
    """Executes an individual end-to-end subsystem functionality test."""
    return AdminTestingService.run_system_test(test_id=req.test_id, params=req.params)


@router.post("/run-all-tests")
def run_all_system_tests() -> Dict[str, Any]:
    """Runs all 10 core subsystem functionality smoke tests and returns aggregated scorecard."""
    return AdminTestingService.run_all_system_tests()


@router.get("/deployment-config")
def get_deployment_config() -> Dict[str, Any]:
    """Returns free cloud deployment blueprints, zero-cost AI guides, and production configs."""
    return AdminTestingService.get_deployment_config()
