"""REST API endpoints for SaaS Control Plane, Plans, Quotas & Usage Governance."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.auth.dependencies import get_current_org_context, get_current_user
from app.auth.context import OrganizationContext
from app.auth.permissions import Permission, has_permission
from app.models.user import User
from app.models.saas import UsageRecord
from app.saas.service import SaaSService
from app.saas.exceptions import SaaSError, PlanNotFoundError, FeatureNotEntitledError, QuotaExceededError
from app.saas.schemas import (
    PlanCatalogResponse,
    PlanCatalogItem,
    OrganizationPlanAssignmentResponse,
    EntitlementsResponse,
    QuotaSummaryResponse,
    UsageSummaryResponse,
    MetricUsageHistoryResponse,
    MetricUsageDataPoint,
    PlanSelectRequest,
    QuotaOverrideRequest,
    StatusUpdateRequest,
    SaaSAuditEventListResponse,
    SaaSAuditEventResponse,
)

router = APIRouter(prefix="/saas", tags=["SaaS Control Plane & Quotas"])


@router.get("/plans", response_model=PlanCatalogResponse)
def list_catalog_plans(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Returns the catalog of available product plan tiers for comparison."""
    plans = SaaSService.list_catalog_plans(db)
    return PlanCatalogResponse(
        plans=[PlanCatalogItem(**p) for p in plans],
        total=len(plans),
    )


@router.get("/plan", response_model=OrganizationPlanAssignmentResponse)
def get_organization_plan(
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Returns the active SaaS plan assignment and trial status for the current organization."""
    if not has_permission(org_context.role, Permission.SAAS_VIEW_PLAN.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_VIEW_PLAN required.",
        )

    assignment = SaaSService.get_organization_assignment(db, org_context.organization_id)
    plan = assignment.plan
    plan_version = assignment.plan_version

    return OrganizationPlanAssignmentResponse(
        id=assignment.id,
        organization_id=assignment.organization_id,
        plan_id=assignment.plan_id,
        plan_code=plan.code if plan else "UNKNOWN",
        plan_name=plan.name if plan else "Unknown Plan",
        plan_version=plan_version.version if plan_version else 1,
        status=assignment.status,
        trial_starts_at=assignment.trial_starts_at,
        trial_ends_at=assignment.trial_ends_at,
        grace_ends_at=assignment.grace_ends_at,
        custom_quota_overrides=assignment.custom_quota_overrides,
        custom_entitlement_overrides=assignment.custom_entitlement_overrides,
        assigned_at=assignment.assigned_at,
        updated_at=assignment.updated_at,
    )


@router.get("/entitlements", response_model=EntitlementsResponse)
def get_organization_entitlements(
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Returns resolved capability entitlements for the organization."""
    if not has_permission(org_context.role, Permission.SAAS_VIEW_PLAN.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_VIEW_PLAN required.",
        )

    entitlements_data = SaaSService.get_resolved_entitlements(db, org_context.organization_id)
    return EntitlementsResponse(**entitlements_data)


@router.get("/quotas", response_model=QuotaSummaryResponse)
def get_organization_quotas(
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Returns all quota limits, consumed quantities, remaining units, and health states."""
    if not has_permission(org_context.role, Permission.SAAS_VIEW_USAGE.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_VIEW_USAGE required.",
        )

    summary = SaaSService.get_quota_summary(db, org_context.organization_id)
    return QuotaSummaryResponse(**summary)


@router.get("/usage", response_model=UsageSummaryResponse)
def get_organization_usage(
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Returns overall usage breakdown across all telemetry metrics."""
    if not has_permission(org_context.role, Permission.SAAS_VIEW_USAGE.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_VIEW_USAGE required.",
        )

    summary = SaaSService.get_quota_summary(db, org_context.organization_id)
    return UsageSummaryResponse(**summary)


@router.get("/usage/{metric}", response_model=MetricUsageHistoryResponse)
def get_metric_usage_history(
    metric: str,
    limit: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Returns historical usage data points for a specific metric."""
    if not has_permission(org_context.role, Permission.SAAS_VIEW_USAGE.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_VIEW_USAGE required.",
        )

    metric_upper = metric.upper()
    records = db.query(UsageRecord).filter(
        UsageRecord.organization_id == org_context.organization_id,
        UsageRecord.metric == metric_upper,
    ).order_by(UsageRecord.occurred_at.desc()).limit(limit).all()

    total_qty = sum(r.quantity for r in records)
    data_points = [
        MetricUsageDataPoint(
            id=r.id,
            metric=r.metric,
            quantity=r.quantity,
            source=r.source,
            reference_id=r.reference_id,
            period_bucket=r.period_bucket,
            occurred_at=r.occurred_at,
        )
        for r in records
    ]

    return MetricUsageHistoryResponse(
        organization_id=org_context.organization_id,
        metric=metric_upper,
        total_quantity=total_qty,
        records=data_points,
    )


@router.get("/features")
def get_feature_gates(
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Returns a map of boolean feature flags enabled for the organization."""
    if not has_permission(org_context.role, Permission.SAAS_VIEW_PLAN.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_VIEW_PLAN required.",
        )

    entitlements_data = SaaSService.get_resolved_entitlements(db, org_context.organization_id)
    features = {
        k: SaaSService.check_feature_entitled(db, org_context.organization_id, k)
        for k in entitlements_data["entitlements"].keys()
    }
    return {
        "organization_id": org_context.organization_id,
        "features": features,
    }


@router.post("/plan/select", response_model=OrganizationPlanAssignmentResponse)
def select_plan(
    payload: PlanSelectRequest,
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Assigns or changes the organization's plan tier (Placeholder for future commercial billing)."""
    if not has_permission(org_context.role, Permission.SAAS_MANAGE_PLAN.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_MANAGE_PLAN required.",
        )

    try:
        assignment = SaaSService.assign_plan(
            db=db,
            organization_id=org_context.organization_id,
            plan_code=payload.plan_code,
            status=payload.status or "ACTIVE",
            user_id=org_context.user_id,
        )
        plan = assignment.plan
        plan_version = assignment.plan_version
        return OrganizationPlanAssignmentResponse(
            id=assignment.id,
            organization_id=assignment.organization_id,
            plan_id=assignment.plan_id,
            plan_code=plan.code if plan else "UNKNOWN",
            plan_name=plan.name if plan else "Unknown Plan",
            plan_version=plan_version.version if plan_version else 1,
            status=assignment.status,
            trial_starts_at=assignment.trial_starts_at,
            trial_ends_at=assignment.trial_ends_at,
            grace_ends_at=assignment.grace_ends_at,
            custom_quota_overrides=assignment.custom_quota_overrides,
            custom_entitlement_overrides=assignment.custom_entitlement_overrides,
            assigned_at=assignment.assigned_at,
            updated_at=assignment.updated_at,
        )
    except PlanNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=e.message)
    except SaaSError as e:
        raise HTTPException(status_code=e.status_code, detail=e.message)


@router.post("/overrides", response_model=OrganizationPlanAssignmentResponse)
def set_quota_overrides(
    payload: QuotaOverrideRequest,
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Sets custom organization-level quota or entitlement overrides."""
    if not has_permission(org_context.role, Permission.SAAS_MANAGE_QUOTAS.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_MANAGE_QUOTAS required (Owner/Admin).",
        )

    assignment = SaaSService.set_overrides(
        db=db,
        organization_id=org_context.organization_id,
        quota_overrides=payload.quota_overrides,
        entitlement_overrides=payload.entitlement_overrides,
        user_id=org_context.user_id,
    )
    plan = assignment.plan
    plan_version = assignment.plan_version
    return OrganizationPlanAssignmentResponse(
        id=assignment.id,
        organization_id=assignment.organization_id,
        plan_id=assignment.plan_id,
        plan_code=plan.code if plan else "UNKNOWN",
        plan_name=plan.name if plan else "Unknown Plan",
        plan_version=plan_version.version if plan_version else 1,
        status=assignment.status,
        trial_starts_at=assignment.trial_starts_at,
        trial_ends_at=assignment.trial_ends_at,
        grace_ends_at=assignment.grace_ends_at,
        custom_quota_overrides=assignment.custom_quota_overrides,
        custom_entitlement_overrides=assignment.custom_entitlement_overrides,
        assigned_at=assignment.assigned_at,
        updated_at=assignment.updated_at,
    )


@router.post("/status", response_model=OrganizationPlanAssignmentResponse)
def update_assignment_status(
    payload: StatusUpdateRequest,
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Updates the organization plan status (e.g. SUSPENDED, ACTIVE, GRACE)."""
    if not has_permission(org_context.role, Permission.SAAS_MANAGE_PLAN.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_MANAGE_PLAN required.",
        )

    assignment = SaaSService.update_assignment_status(
        db=db,
        organization_id=org_context.organization_id,
        status=payload.status,
        user_id=org_context.user_id,
    )
    plan = assignment.plan
    plan_version = assignment.plan_version
    return OrganizationPlanAssignmentResponse(
        id=assignment.id,
        organization_id=assignment.organization_id,
        plan_id=assignment.plan_id,
        plan_code=plan.code if plan else "UNKNOWN",
        plan_name=plan.name if plan else "Unknown Plan",
        plan_version=plan_version.version if plan_version else 1,
        status=assignment.status,
        trial_starts_at=assignment.trial_starts_at,
        trial_ends_at=assignment.trial_ends_at,
        grace_ends_at=assignment.grace_ends_at,
        custom_quota_overrides=assignment.custom_quota_overrides,
        custom_entitlement_overrides=assignment.custom_entitlement_overrides,
        assigned_at=assignment.assigned_at,
        updated_at=assignment.updated_at,
    )


@router.get("/audit", response_model=SaaSAuditEventListResponse)
def list_saas_audit_events(
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
):
    """Returns the immutable SaaS audit trail for the organization."""
    if not has_permission(org_context.role, Permission.SAAS_VIEW_PLAN.value):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied: SAAS_VIEW_PLAN required.",
        )

    events = db.query(SaaSService.get_organization_assignment(db, org_context.organization_id).__class__).filter().all()
    from app.saas.repository import SaaSRepository
    audit_events = SaaSRepository.list_audit_events(db, org_context.organization_id, limit=limit)

    return SaaSAuditEventListResponse(
        items=[
            SaaSAuditEventResponse(
                id=ev.id,
                organization_id=ev.organization_id,
                user_id=ev.user_id,
                event_type=ev.event_type,
                action=ev.action,
                details=ev.details,
                created_at=ev.created_at,
            )
            for ev in audit_events
        ],
        total=len(audit_events),
    )
