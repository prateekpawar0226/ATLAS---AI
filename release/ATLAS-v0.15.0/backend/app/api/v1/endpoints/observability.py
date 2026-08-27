from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.observability import (
    ObservabilitySummaryResponse,
    LatencyMetricsResponse,
    ErrorMetricsResponse,
    ToolObservabilityResponse,
    RetrievalObservabilityResponse,
)
from app.services.observability_service import observability_service

router = APIRouter(prefix="/observability", tags=["Observability"])


@router.get(
    "/summary",
    response_model=ObservabilitySummaryResponse,
    summary="Get system observability summary",
)
def get_observability_summary(db: Session = Depends(get_db)):
    """Returns high-level system metrics: total requests, error rates, p50 and p95 latencies."""
    return observability_service.get_summary(db)


@router.get(
    "/latency",
    response_model=LatencyMetricsResponse,
    summary="Get latency distribution across stages",
)
def get_latency_metrics(db: Session = Depends(get_db)):
    """Returns latency percentiles (avg, min, max, p50, p95) for overall requests and individual stages."""
    return observability_service.get_latency_metrics(db)


@router.get(
    "/errors",
    response_model=ErrorMetricsResponse,
    summary="Get error counts and category breakdown",
)
def get_error_metrics(db: Session = Depends(get_db)):
    """Returns aggregated error statistics and taxonomy classification."""
    return observability_service.get_error_metrics(db)


@router.get(
    "/tools",
    response_model=ToolObservabilityResponse,
    summary="Get tool usage and reliability metrics",
)
def get_tool_metrics(db: Session = Depends(get_db)):
    """Returns tool invocation frequencies, execution success rates, and average durations per tool."""
    return observability_service.get_tool_metrics(db)


@router.get(
    "/retrieval",
    response_model=RetrievalObservabilityResponse,
    summary="Get knowledge retrieval latency and volume metrics",
)
def get_retrieval_metrics(db: Session = Depends(get_db)):
    """Returns knowledge retrieval search volume and latency percentiles."""
    return observability_service.get_retrieval_metrics(db)


@router.get(
    "/devops",
    summary="Get runtime DevOps and infrastructure metrics",
)
def get_devops_metrics():
    """Returns real-time in-memory request metrics, database pool stats, and storage capacity."""
    from app.observability.metrics import metrics_collector
    from app.db.session import get_database_pool_stats
    from app.core.storage_health import get_storage_health

    return {
        "metrics": metrics_collector.get_snapshot(),
        "database_pool": get_database_pool_stats(),
        "storage": get_storage_health(),
    }

