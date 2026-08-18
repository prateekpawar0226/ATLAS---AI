"""Custom exception classes for SaaS Control Plane, Plans, Quotas & Usage Governance."""


class SaaSError(Exception):
    """Base exception for all SaaS control plane errors."""
    def __init__(self, message: str, status_code: int = 400, error_code: str = "SAAS_ERROR"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code


class PlanNotFoundError(SaaSError):
    """Raised when a requested plan or plan version does not exist."""
    def __init__(self, plan_code_or_id: str):
        super().__init__(
            f"Plan or PlanVersion '{plan_code_or_id}' was not found.",
            status_code=404,
            error_code="PLAN_NOT_FOUND",
        )


class QuotaExceededError(SaaSError):
    """Raised when an operation is blocked due to an exhausted quota limit."""
    def __init__(
        self,
        quota_key: str,
        limit: float,
        used: float,
        requested: float = 1.0,
        period: str = "MONTHLY",
    ):
        super().__init__(
            f"Quota '{quota_key}' exceeded. Limit: {limit}, Used: {used}, Requested: {requested}, Period: {period}.",
            status_code=403,
            error_code="QUOTA_EXCEEDED",
        )
        self.quota_key = quota_key
        self.limit = limit
        self.used = used
        self.requested = requested
        self.period = period
        self.remaining = max(0.0, limit - used)


class FeatureNotEntitledError(SaaSError):
    """Raised when an organization attempts to use a feature not included in its plan entitlements."""
    def __init__(self, feature_key: str, plan_code: str):
        super().__init__(
            f"Feature '{feature_key}' is not available on your current plan ({plan_code}).",
            status_code=403,
            error_code="FEATURE_NOT_ENTITLED",
        )
        self.feature_key = feature_key
        self.plan_code = plan_code


class OrganizationSuspendedError(SaaSError):
    """Raised when an organization is in SUSPENDED or CANCELLED state and attempts restricted actions."""
    def __init__(self, status: str = "SUSPENDED"):
        super().__init__(
            f"Organization is currently {status}. Active operations are restricted.",
            status_code=403,
            error_code="ORGANIZATION_SUSPENDED",
        )
        self.status = status


class InvalidUsageQuantityError(SaaSError):
    """Raised when an invalid, negative, or impossible usage quantity is submitted."""
    def __init__(self, quantity: float, reason: str = "Quantity must be a positive finite number."):
        super().__init__(
            f"Invalid usage quantity {quantity}: {reason}",
            status_code=422,
            error_code="INVALID_USAGE_QUANTITY",
        )


class DuplicateUsageEventError(SaaSError):
    """Raised when a duplicate usage event key is submitted (idempotency conflict)."""
    def __init__(self, event_key: str):
        super().__init__(
            f"Duplicate usage event key '{event_key}' already processed.",
            status_code=409,
            error_code="DUPLICATE_USAGE_EVENT",
        )


class ReservationNotFoundError(SaaSError):
    """Raised when a quota reservation cannot be found."""
    def __init__(self, reservation_key: str):
        super().__init__(
            f"Quota reservation '{reservation_key}' was not found.",
            status_code=404,
            error_code="RESERVATION_NOT_FOUND",
        )


class ReservationExpiredError(SaaSError):
    """Raised when attempting to commit an expired quota reservation."""
    def __init__(self, reservation_key: str):
        super().__init__(
            f"Quota reservation '{reservation_key}' has expired.",
            status_code=410,
            error_code="RESERVATION_EXPIRED",
        )
