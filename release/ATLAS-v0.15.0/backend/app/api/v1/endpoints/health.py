"""Health, Liveness, and Readiness endpoints for container lifecycle and monitoring."""

from datetime import datetime, timezone
from typing import Any, Dict, Optional
from fastapi import APIRouter, Response, status
from pydantic import BaseModel, Field
from app.core.config import settings
from app.db.session import check_database_health
from app.core.storage_health import get_storage_health
from app.observability.health import SystemHealthInspector

router = APIRouter()


class DatabaseHealthResponse(BaseModel):
    status: str = Field(..., description="Database connection status ('connected', 'disconnected', 'not_configured')")
    latency_ms: Optional[float] = Field(None, description="Query round-trip latency in milliseconds")
    message: str = Field(..., description="Human-readable status message")
    error: Optional[str] = Field(None, description="Error detail if unavailable")


class LivenessResponse(BaseModel):
    status: str = Field(default="alive", description="Process liveness status")
    service: str = Field(default="atlas-api")
    version: str
    environment: str
    timestamp: datetime


class ReadinessResponse(BaseModel):
    status: str = Field(..., description="Readiness status ('ready' or 'not_ready')")
    service: str = Field(default="atlas-api")
    version: str
    environment: str
    timestamp: datetime
    database: DatabaseHealthResponse
    storage_status: str


class FullHealthResponse(BaseModel):
    status: str = Field(default="ok", description="High-level API status")
    service: str = Field(default="atlas-api", description="Service identifier")
    version: str = Field(default="0.15.0", description="Application version")
    environment: str = Field(default="development", description="Current runtime environment")
    timestamp: datetime = Field(..., description="Server timestamp (UTC ISO8601)")
    database: DatabaseHealthResponse = Field(..., description="Database connectivity status")


@router.get(
    "/health/live",
    response_model=LivenessResponse,
    status_code=status.HTTP_200_OK,
    summary="Process Liveness Check",
    description="Returns process liveness. Does NOT depend on external database connectivity.",
)
def get_liveness() -> Dict[str, Any]:
    """Kubernetes / Docker liveness probe: verifies process is alive."""
    return SystemHealthInspector.inspect_liveness()


@router.get(
    "/health/ready",
    response_model=ReadinessResponse,
    summary="Service Readiness Probe",
    description="Returns whether the application is initialized and capable of serving traffic.",
)
def get_readiness(response: Response) -> Dict[str, Any]:
    """Kubernetes / Docker readiness probe: verifies database connectivity and core readiness."""
    db_health = check_database_health()
    is_ready, readiness_data = SystemHealthInspector.inspect_readiness()
    if db_health.get("status") != "connected":
        is_ready = False

    if not is_ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return {
        "status": "ready" if is_ready else "not_ready",
        "service": readiness_data.get("service", "atlas-api"),
        "version": settings.VERSION,
        "environment": getattr(settings, "ENVIRONMENT", "development"),
        "timestamp": datetime.now(timezone.utc),
        "database": db_health,
        "storage_status": readiness_data["components"]["storage"].get("status", "unknown"),
    }


@router.get(
    "/health",
    response_model=FullHealthResponse,
    status_code=status.HTTP_200_OK,
    summary="System Health & Status Check",
    description="Returns service availability, runtime environment, and PostgreSQL connection status.",
)
def get_health() -> Dict[str, Any]:
    """Full health endpoint for backward-compatibility and monitoring dashboards."""
    full_health = SystemHealthInspector.inspect_full_health()
    return {
        "status": full_health.get("status", "ok"),
        "service": full_health.get("service", "atlas-api"),
        "version": settings.VERSION,
        "environment": getattr(settings, "ENVIRONMENT", "development"),
        "timestamp": datetime.now(timezone.utc),
        "database": full_health.get("database", check_database_health()),
    }
