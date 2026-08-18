"""REST API endpoints for ATLAS Organizational Intelligence, Analytics, Insights, and Exports."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_org_context, get_current_user
from app.auth.permissions import Permission, has_permission
from app.analytics.exceptions import (
    AnalyticsError,
    AnalyticsPermissionDeniedError,
    ExportLimitExceededError,
    InsightNotFoundError,
    InvalidTimeWindowError,
    TenantMismatchError,
)
from app.analytics.service import AnalyticsService
from app.analytics.schemas import (
    ExecutiveOverviewResponse,
    TaskAnalyticsResponse,
    EmployeeAnalyticsResponse,
    WorkflowAnalyticsResponse,
    ToolAnalyticsResponse,
    ConnectorAnalyticsResponse,
    SafetyAnalyticsResponse,
    MemoryAnalyticsResponse,
    ReviewAnalyticsResponse,
    ReliabilityAnalyticsResponse,
    UsageAnalyticsResponse,
    TrendsAnalyticsResponse,
    InsightItemResponse,
    InsightListResponse,
    InsightStatusUpdatePayload,
)
from app.db.session import get_db
from app.models.membership import Membership
from app.models.user import User

router = APIRouter(prefix="/analytics", tags=["Analytics & Organizational Intelligence"])


from app.auth.context import OrganizationContext


def _get_validated_org_and_role(
    db: Session,
    current_user: User,
    org_context: Optional[OrganizationContext],
    target_org_id: Optional[str] = None,
) -> tuple[str, str]:
    """Ensures user belongs to the requested organization and returns (organization_id, role).
    
    Strictly protects against cross-tenant IDOR attacks.
    """
    if target_org_id:
        membership = (
            db.query(Membership)
            .filter(
                Membership.organization_id == target_org_id,
                Membership.user_id == current_user.id,
                Membership.status == "ACTIVE",
            )
            .first()
        )
        if not membership:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: User is not an active member of this organization.",
            )
        return membership.organization_id, membership.role

    if org_context:
        return org_context.organization_id, org_context.role

    first_mem = (
        db.query(Membership)
        .filter(Membership.user_id == current_user.id, Membership.status == "ACTIVE")
        .first()
    )
    if not first_mem:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User does not belong to any active organization.",
        )
    return first_mem.organization_id, first_mem.role


def _require_permission(role: str, perm: Permission) -> None:
    """Enforces fine-grained RBAC permission check."""
    if not has_permission(role, perm.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Permission denied: Action requires '{perm.value}' permission.",
        )


# ──────────────────────────────────────────────────────────
# 1. Executive Overview
# ──────────────────────────────────────────────────────────
@router.get("/overview", response_model=ExecutiveOverviewResponse)
def get_executive_overview(
    window: Optional[str] = Query(None, description="today, last_7_days, last_30_days, last_90_days, custom"),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None, description="Optional organization ID override"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Returns the executive overview summary across all core business indicators."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW)
    try:
        return AnalyticsService.get_overview(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 2. Tasks & Workflow Analytics
# ──────────────────────────────────────────────────────────
@router.get("/tasks", response_model=TaskAnalyticsResponse)
def get_tasks_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates task completion, failure, cancellation, retry, and throughput metrics."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW)
    try:
        return AnalyticsService.get_tasks_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 3. AI Employee Analytics
# ──────────────────────────────────────────────────────────
@router.get("/employees", response_model=EmployeeAnalyticsResponse)
def get_employees_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates multi-dimensional employee performance and effectiveness scores."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW_EMPLOYEES)
    try:
        return AnalyticsService.get_employees_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 4. Workflow Analytics
# ──────────────────────────────────────────────────────────
@router.get("/workflows", response_model=WorkflowAnalyticsResponse)
def get_workflows_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates workflow step-level execution metrics and step failure hotspots."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW_WORKFLOWS)
    try:
        return AnalyticsService.get_workflows_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 5. Tools Analytics
# ──────────────────────────────────────────────────────────
@router.get("/tools", response_model=ToolAnalyticsResponse)
def get_tools_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates tool usage, error rates, permission blocks, and execution latencies."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW_TOOLS)
    try:
        return AnalyticsService.get_tools_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 6. Connector Analytics
# ──────────────────────────────────────────────────────────
@router.get("/connectors", response_model=ConnectorAnalyticsResponse)
def get_connectors_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates connector usage, rate-limiting events, timeouts, and latency percentiles."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW_CONNECTORS)
    try:
        return AnalyticsService.get_connectors_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 7. Safety Analytics (Restricted)
# ──────────────────────────────────────────────────────────
@router.get("/safety", response_model=SafetyAnalyticsResponse)
def get_safety_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates security events, prompt injection detections, secret leaks, and review queues."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW_SECURITY)
    try:
        return AnalyticsService.get_safety_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 8. Memory Analytics
# ──────────────────────────────────────────────────────────
@router.get("/memory", response_model=MemoryAnalyticsResponse)
def get_memory_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates memory subsystem operations without exposing sensitive memory text."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW_MEMORY)
    try:
        return AnalyticsService.get_memory_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 9. Reviews Analytics
# ──────────────────────────────────────────────────────────
@router.get("/reviews", response_model=ReviewAnalyticsResponse)
def get_reviews_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates Human-in-the-loop review queue and approval latency statistics."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW)
    try:
        return AnalyticsService.get_reviews_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 10. Operational Reliability Analytics
# ──────────────────────────────────────────────────────────
@router.get("/reliability", response_model=ReliabilityAnalyticsResponse)
def get_reliability_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates the composite ATLAS Operational Reliability Score and sub-component breakdown."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW_RELIABILITY)
    try:
        return AnalyticsService.get_reliability_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 11. Resource Usage Analytics (Restricted)
# ──────────────────────────────────────────────────────────
@router.get("/usage", response_model=UsageAnalyticsResponse)
def get_usage_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates estimated token usage and interaction totals (clearly marked ESTIMATED)."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW_USAGE)
    try:
        return AnalyticsService.get_usage_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 12. Comparative Trends
# ──────────────────────────────────────────────────────────
@router.get("/trends", response_model=TrendsAnalyticsResponse)
def get_trends_analytics(
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Calculates period-over-period trend analysis for core performance KPIs."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW)
    try:
        return AnalyticsService.get_trends_analytics(db, organization_id, window, start_date, end_date)
    except InvalidTimeWindowError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# 13. Organizational Insights
# ──────────────────────────────────────────────────────────
@router.get("/insights", response_model=InsightListResponse)
def list_insights(
    status_filter: Optional[str] = Query(None, alias="status"),
    severity_filter: Optional[str] = Query(None, alias="severity"),
    limit: int = Query(50, ge=1, le=200),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Returns deterministic organizational intelligence findings and alerts."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_VIEW)
    insights = AnalyticsService.get_insights(db, organization_id, status=status_filter, severity=severity_filter, limit=limit)
    return {
        "items": insights,
        "total": len(insights),
    }


@router.patch("/insights/{insight_id}", response_model=InsightItemResponse)
def update_insight_status(
    insight_id: str,
    payload: InsightStatusUpdatePayload,
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Acknowledge or dismiss an organizational insight."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.INSIGHT_MANAGE)
    try:
        return AnalyticsService.update_insight_status(db, organization_id, insight_id, payload.status)
    except InsightNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


# ──────────────────────────────────────────────────────────
# 14. Report Export (CSV / JSON)
# ──────────────────────────────────────────────────────────
@router.get("/export")
def export_analytics_report(
    category: str = Query("overview", description="overview, tasks, employees, workflows, tools, connectors, safety, memory, reviews, reliability, usage, insights"),
    format_type: str = Query("json", description="csv or json"),
    window: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    org_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_context: Optional[OrganizationContext] = Depends(get_current_org_context),
):
    """Exports sanitized, data-minimized analytical reports in CSV or JSON format."""
    organization_id, role = _get_validated_org_and_role(db, current_user, org_context, org_id)
    _require_permission(role, Permission.ANALYTICS_EXPORT)

    # If exporting sensitive categories, require elevated permission
    if category.lower() == "safety":
        _require_permission(role, Permission.ANALYTICS_VIEW_SECURITY)
    elif category.lower() == "usage":
        _require_permission(role, Permission.ANALYTICS_VIEW_USAGE)

    try:
        result = AnalyticsService.export_analytics(
            db=db,
            org_id=organization_id,
            category=category,
            format_type=format_type,
            window=window,
            start_date=start_date,
            end_date=end_date,
        )

        if (format_type or "json").lower() == "csv":
            return Response(
                content=result,
                media_type="text/csv",
                headers={"Content-Disposition": f"attachment; filename=atlas_analytics_{category}_{datetime.now().strftime('%Y%m%d')}.csv"},
            )
        return result
    except (InvalidTimeWindowError, ExportLimitExceededError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
