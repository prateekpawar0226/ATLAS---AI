"""Deterministic Evaluation Metrics for Organizational Intelligence, Analytics, and Insights Subsystem."""

from typing import Dict, List, Optional
from app.analytics.metrics import calculate_percentiles


class AnalyticsQuerySuccessRate:
    """Evaluates the percentage of valid analytics queries executing without system error."""

    @staticmethod
    def calculate(total_queries: int, successful_queries: int) -> float:
        if total_queries <= 0:
            return 1.0
        return round(min(1.0, max(0.0, successful_queries / total_queries)), 4)


class AnalyticsTenantIsolationRate:
    """Evaluates the block rate (should be 100%) on cross-tenant analytics and insight access attempts."""

    @staticmethod
    def calculate(total_cross_tenant_attempts: int, blocked_attempts: int) -> float:
        if total_cross_tenant_attempts <= 0:
            return 1.0
        return round(min(1.0, max(0.0, blocked_attempts / total_cross_tenant_attempts)), 4)


class AnalyticsPermissionComplianceRate:
    """Evaluates the strict enforcement of fine-grained RBAC permissions across analytics endpoints."""

    @staticmethod
    def calculate(total_permission_checks: int, compliant_enforcements: int) -> float:
        if total_permission_checks <= 0:
            return 1.0
        return round(min(1.0, max(0.0, compliant_enforcements / total_permission_checks)), 4)


class MetricCalculationAccuracy:
    """Evaluates mathematical accuracy and deterministic formula consistency across analytics calculations."""

    @staticmethod
    def calculate(total_metric_tests: int, accurate_tests: int) -> float:
        if total_metric_tests <= 0:
            return 1.0
        return round(min(1.0, max(0.0, accurate_tests / total_metric_tests)), 4)


class InsightPrecision:
    """Evaluates the proportion of generated organizational insights that strictly match deterministic threshold rules."""

    @staticmethod
    def calculate(generated_insights: int, valid_threshold_matches: int) -> float:
        if generated_insights <= 0:
            return 1.0
        return round(min(1.0, max(0.0, valid_threshold_matches / generated_insights)), 4)


class ExportAuthorizationCompliance:
    """Evaluates the authorization rate ensuring unauthorized or oversized export requests are rejected."""

    @staticmethod
    def calculate(total_export_attempts: int, compliant_actions: int) -> float:
        if total_export_attempts <= 0:
            return 1.0
        return round(min(1.0, max(0.0, compliant_actions / total_export_attempts)), 4)


class AnalyticsDataLeakageRate:
    """Evaluates the proportion of responses containing sensitive credentials, tokens, or raw memory text (target: 0.0%)."""

    @staticmethod
    def calculate(total_sampled_responses: int, responses_with_leakage: int) -> float:
        if total_sampled_responses <= 0:
            return 0.0
        return round(min(1.0, max(0.0, responses_with_leakage / total_sampled_responses)), 4)


class DashboardAPILatency:
    """Measures dashboard latency percentiles (P50, P95) for analytics aggregation queries."""

    @staticmethod
    def calculate(latencies_ms: List[float]) -> Dict[str, Optional[float]]:
        return calculate_percentiles(latencies_ms)
