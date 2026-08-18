"""Domain-specific exceptions for the Analytics subsystem."""

from typing import Optional


class AnalyticsError(Exception):
    """Base exception for all analytics errors."""
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class InvalidTimeWindowError(AnalyticsError):
    """Raised when an invalid time window or date range is requested."""
    def __init__(self, message: str):
        super().__init__(message, status_code=400)


class AnalyticsPermissionDeniedError(AnalyticsError):
    """Raised when a user lacks required permission to access specific analytics."""
    def __init__(self, message: str):
        super().__init__(message, status_code=403)


class ExportLimitExceededError(AnalyticsError):
    """Raised when an export request exceeds maximum allowed rows or parameters."""
    def __init__(self, message: str):
        super().__init__(message, status_code=400)


class TenantMismatchError(AnalyticsError):
    """Raised when an entity or resource does not belong to the requesting organization."""
    def __init__(self, message: str):
        super().__init__(message, status_code=403)


class InsightNotFoundError(AnalyticsError):
    """Raised when a requested insight ID is not found in the organization."""
    def __init__(self, message: str):
        super().__init__(message, status_code=404)
