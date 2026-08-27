"""REST endpoints for Beta Release Gates, Readiness Scorecard, and Cost Telemetry."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.release.engine import release_gate_engine, ReadinessSummary
from app.observability.cost import cost_collector
from app.observability.metrics import metrics_collector
from app.auth.context import OrganizationContext
from app.auth.dependencies import get_current_org_context

router = APIRouter(prefix="/release", tags=["Release & Readiness"])


@router.get(
    "/readiness",
    response_model=ReadinessSummary,
    summary="Get Beta Readiness Scorecard",
    description="Returns calculated production readiness score, 15 release checks, and release blockers.",
)
def get_readiness_scorecard():
    """Returns the latest evaluated readiness scorecard."""
    return release_gate_engine.get_latest_readiness()


@router.post(
    "/validate",
    response_model=ReadinessSummary,
    summary="Run Live Release Gate Validation",
    description="Re-runs all 15 release checks deterministically and computes a fresh scorecard.",
)
def run_live_validation(db: Session = Depends(get_db)):
    """Executes a fresh evaluation of all release checks."""
    return release_gate_engine.evaluate_all(db_session=db)


@router.get(
    "/cost-overview",
    summary="Get Cost Awareness & Resource Telemetry",
    description="Returns estimated token usage, model compute costs, and operation averages.",
)
def get_cost_overview(
    org_ctx: Optional[OrganizationContext] = Depends(get_current_org_context),
    organization_id: Optional[str] = Query(None),
):
    """Returns cost telemetry for the requested or current organization."""
    target_org_id = organization_id or (org_ctx.organization_id if org_ctx else "default")
    return cost_collector.get_organization_cost_summary(target_org_id)


@router.get(
    "/metrics-overview",
    summary="Get Full Internal Observability Metrics",
    description="Returns internal counters, gauges, histograms, and percentile latencies.",
)
def get_metrics_overview():
    """Returns internal application metrics summary."""
    return metrics_collector.get_summary()
