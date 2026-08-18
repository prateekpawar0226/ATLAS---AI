from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.gateway.gateway import ai_gateway
from app.schemas.evaluation import (
    EvaluationCaseCreate,
    EvaluationCaseResponse,
    EvaluationCaseListResponse,
    EvaluationRunCreate,
    EvaluationRunResponse,
    EvaluationRunListResponse,
    EvaluationCaseResultResponse,
    EvaluationCaseResultListResponse,
    EvaluationMetricsSummaryResponse,
)
from app.services.evaluation_service import evaluation_service

router = APIRouter(prefix="/evaluations", tags=["Evaluations"])


@router.post(
    "/runs",
    response_model=EvaluationRunResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Execute an evaluation benchmark run",
)
def create_evaluation_run(
    payload: Optional[EvaluationRunCreate] = None,
    db: Session = Depends(get_db),
):
    """Executes a full evaluation run against all active test cases and computes aggregate quality metrics."""
    dataset_name = payload.dataset_name if payload else "synthetic_v1"
    run = evaluation_service.execute_evaluation_run(db=db, dataset_name=dataset_name, gateway=ai_gateway)
    return run


@router.get(
    "/runs",
    response_model=EvaluationRunListResponse,
    summary="List past evaluation runs",
)
def list_evaluation_runs(db: Session = Depends(get_db)):
    """Retrieves all past evaluation runs chronologically."""
    runs = evaluation_service.list_runs(db)
    return EvaluationRunListResponse(runs=runs, total_runs=len(runs))


@router.get(
    "/runs/{run_id}",
    response_model=EvaluationRunResponse,
    summary="Get evaluation run details",
)
def get_evaluation_run(run_id: str, db: Session = Depends(get_db)):
    """Retrieves a specific evaluation run by ID."""
    run = evaluation_service.get_run(db, run_id)
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Evaluation run with id '{run_id}' not found.",
        )
    return run


@router.get(
    "/runs/{run_id}/results",
    response_model=EvaluationCaseResultListResponse,
    summary="Get case-by-case outcomes for an evaluation run",
)
def get_evaluation_run_results(run_id: str, db: Session = Depends(get_db)):
    """Retrieves individual test case results for a specified evaluation run."""
    run = evaluation_service.get_run(db, run_id)
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Evaluation run with id '{run_id}' not found.",
        )
    results = evaluation_service.get_run_results(db, run_id)
    return EvaluationCaseResultListResponse(results=results, total_results=len(results))


@router.get(
    "/metrics",
    response_model=EvaluationMetricsSummaryResponse,
    summary="Get latest evaluation quality metrics",
)
def get_latest_evaluation_metrics(db: Session = Depends(get_db)):
    """Returns the aggregate AI quality metrics from the most recent completed evaluation run."""
    return evaluation_service.get_latest_metrics(db)


@router.get(
    "/cases",
    response_model=EvaluationCaseListResponse,
    summary="List evaluation test cases",
)
def list_evaluation_cases(
    active_only: bool = Query(True, description="Filter for active cases only"),
    db: Session = Depends(get_db),
):
    """Lists all evaluation benchmark test cases."""
    cases = evaluation_service.list_cases(db, active_only=active_only)
    if not cases:
        cases = evaluation_service.seed_default_cases(db)
    return EvaluationCaseListResponse(cases=cases, total_cases=len(cases))


@router.post(
    "/cases",
    response_model=EvaluationCaseResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a custom evaluation test case",
)
def create_evaluation_case(
    payload: EvaluationCaseCreate,
    db: Session = Depends(get_db),
):
    """Creates a custom evaluation test case for benchmark testing."""
    case = evaluation_service.create_case(
        db=db,
        category=payload.category,
        question=payload.question,
        expected_answer_facts=payload.expected_answer_facts,
        expected_sources=payload.expected_sources,
        expected_tools=payload.expected_tools,
        difficulty=payload.difficulty,
        employee_id=payload.employee_id,
    )
    return case
