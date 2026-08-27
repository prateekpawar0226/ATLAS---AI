"""Pydantic schemas for SaaS Control Plane requests and responses."""

from datetime import datetime
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class PlanVersionSchema(BaseModel):
    id: str
    plan_id: str
    version: int
    entitlements: Dict[str, Any]
    quotas: Dict[str, Any]
    effective_from: datetime
    is_active: bool
    created_at: datetime


class PlanCatalogItem(BaseModel):
    id: str
    code: str
    name: str
    description: Optional[str] = None
    status: str
    version: int
    entitlements: Dict[str, Any]
    quotas: Dict[str, Any]
    created_at: datetime


class PlanCatalogResponse(BaseModel):
    plans: List[PlanCatalogItem]
    total: int


class OrganizationPlanAssignmentResponse(BaseModel):
    id: str
    organization_id: str
    plan_id: str
    plan_code: str
    plan_name: str
    plan_version: int
    status: str
    trial_starts_at: Optional[datetime] = None
    trial_ends_at: Optional[datetime] = None
    grace_ends_at: Optional[datetime] = None
    custom_quota_overrides: Optional[Dict[str, Any]] = None
    custom_entitlement_overrides: Optional[Dict[str, Any]] = None
    assigned_at: datetime
    updated_at: datetime


class EntitlementsResponse(BaseModel):
    organization_id: str
    plan_code: str
    entitlements: Dict[str, Any]


class QuotaMeterItem(BaseModel):
    metric: str
    limit: float
    used: float
    remaining: float
    percentage_used: float
    state: str  # AVAILABLE, WARNING, EXHAUSTED, BLOCKED
    period: str  # LIFETIME, DAILY, WEEKLY, MONTHLY
    period_bucket: str
    start_date: str
    end_date: str
    enforcement: str  # BLOCK, WARN, ALLOW


class QuotaSummaryResponse(BaseModel):
    organization_id: str
    plan_code: str
    plan_status: str
    quota_meters: List[QuotaMeterItem]


class UsageSummaryResponse(BaseModel):
    organization_id: str
    plan_code: str
    plan_status: str
    quota_meters: List[QuotaMeterItem]


class MetricUsageDataPoint(BaseModel):
    id: str
    metric: str
    quantity: float
    source: str
    reference_id: Optional[str] = None
    period_bucket: str
    occurred_at: datetime


class MetricUsageHistoryResponse(BaseModel):
    organization_id: str
    metric: str
    total_quantity: float
    records: List[MetricUsageDataPoint]


class PlanSelectRequest(BaseModel):
    plan_code: str
    status: Optional[str] = "ACTIVE"


class QuotaOverrideRequest(BaseModel):
    quota_overrides: Optional[Dict[str, Any]] = None
    entitlement_overrides: Optional[Dict[str, Any]] = None


class StatusUpdateRequest(BaseModel):
    status: str  # TRIAL, ACTIVE, SUSPENDED, GRACE, CANCELLED


class SaaSAuditEventResponse(BaseModel):
    id: str
    organization_id: str
    user_id: Optional[str] = None
    event_type: str
    action: str
    details: Dict[str, Any]
    created_at: datetime


class SaaSAuditEventListResponse(BaseModel):
    items: List[SaaSAuditEventResponse]
    total: int
