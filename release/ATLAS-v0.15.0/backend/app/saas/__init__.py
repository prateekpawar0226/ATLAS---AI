"""SaaS Control Plane, Plans, Quotas & Usage Governance package."""

from app.saas.exceptions import (
    SaaSError,
    PlanNotFoundError,
    QuotaExceededError,
    FeatureNotEntitledError,
    OrganizationSuspendedError,
    InvalidUsageQuantityError,
    DuplicateUsageEventError,
    ReservationNotFoundError,
    ReservationExpiredError,
)
from app.saas.plans import (
    DEFAULT_PLANS,
    get_default_plan_definition,
    seed_default_plans,
)
from app.saas.entitlements import (
    STANDARD_ENTITLEMENT_KEYS,
    resolve_entitlements,
    is_feature_entitled,
    get_entitlement_numeric_limit,
)
from app.saas.quotas import (
    QUOTA_PERIODS,
    STANDARD_QUOTA_KEYS,
    get_period_bucket,
    get_period_date_range,
    evaluate_quota_state,
)
from app.saas.usage import (
    validate_usage_quantity,
    record_usage_event,
)
from app.saas.enforcement import (
    get_current_quota_usage,
    enforce_quota,
    create_quota_reservation,
    commit_quota_reservation,
    release_quota_reservation,
)
from app.saas.repository import SaaSRepository
from app.saas.service import SaaSService

__all__ = [
    "SaaSError",
    "PlanNotFoundError",
    "QuotaExceededError",
    "FeatureNotEntitledError",
    "OrganizationSuspendedError",
    "InvalidUsageQuantityError",
    "DuplicateUsageEventError",
    "ReservationNotFoundError",
    "ReservationExpiredError",
    "DEFAULT_PLANS",
    "get_default_plan_definition",
    "seed_default_plans",
    "STANDARD_ENTITLEMENT_KEYS",
    "resolve_entitlements",
    "is_feature_entitled",
    "get_entitlement_numeric_limit",
    "QUOTA_PERIODS",
    "STANDARD_QUOTA_KEYS",
    "get_period_bucket",
    "get_period_date_range",
    "evaluate_quota_state",
    "validate_usage_quantity",
    "record_usage_event",
    "get_current_quota_usage",
    "enforce_quota",
    "create_quota_reservation",
    "commit_quota_reservation",
    "release_quota_reservation",
    "SaaSRepository",
    "SaaSService",
]
