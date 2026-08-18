"""ATLAS Organizational Intelligence & Analytics Domain Package."""

from app.analytics.service import AnalyticsService
from app.analytics.exceptions import (
    AnalyticsError,
    InvalidTimeWindowError,
    AnalyticsPermissionDeniedError,
    ExportLimitExceededError,
    TenantMismatchError,
    InsightNotFoundError,
)
from app.analytics.time_windows import resolve_time_window, get_previous_comparable_period
from app.analytics.metrics import (
    calculate_rate,
    calculate_percentiles,
    calculate_employee_effectiveness_score,
    calculate_operational_reliability_score,
    calculate_automation_rate,
)
from app.analytics.insights import InsightGenerator
from app.analytics.export import AnalyticsExporter

__all__ = [
    "AnalyticsService",
    "AnalyticsError",
    "InvalidTimeWindowError",
    "AnalyticsPermissionDeniedError",
    "ExportLimitExceededError",
    "TenantMismatchError",
    "InsightNotFoundError",
    "resolve_time_window",
    "get_previous_comparable_period",
    "calculate_rate",
    "calculate_percentiles",
    "calculate_employee_effectiveness_score",
    "calculate_operational_reliability_score",
    "calculate_automation_rate",
    "InsightGenerator",
    "AnalyticsExporter",
]
