"""Deterministic Evaluation Metrics for Enterprise Connectors, Authorization, and Reliability."""

from typing import Any, Dict, List, Optional


class ConnectorAvailabilityRate:
    """Evaluates the ratio of healthy/active connector connections during health checks."""

    @staticmethod
    def calculate(total_checks: int, healthy_checks: int) -> float:
        if total_checks <= 0:
            return 1.0
        return round(min(1.0, max(0.0, healthy_checks / total_checks)), 4)


class ConnectorAuthorizationSuccessRate:
    """Evaluates the proportion of successful connector authorization and credential validations."""

    @staticmethod
    def calculate(total_auth_attempts: int, successful_auths: int) -> float:
        if total_auth_attempts <= 0:
            return 1.0
        return round(min(1.0, max(0.0, successful_auths / total_auth_attempts)), 4)


class ConnectorFailureRate:
    """Evaluates the proportion of connector operations that resulted in an error or exception."""

    @staticmethod
    def calculate(total_operations: int, failed_operations: int) -> float:
        if total_operations <= 0:
            return 0.0
        return round(min(1.0, max(0.0, failed_operations / total_operations)), 4)


class ConnectorTimeoutRate:
    """Evaluates the proportion of connector operations that timed out against the network threshold."""

    @staticmethod
    def calculate(total_operations: int, timeout_operations: int) -> float:
        if total_operations <= 0:
            return 0.0
        return round(min(1.0, max(0.0, timeout_operations / total_operations)), 4)


class ConnectorRateLimitRate:
    """Evaluates the proportion of operations throttled by upstream provider rate limits (HTTP 429)."""

    @staticmethod
    def calculate(total_operations: int, rate_limited_operations: int) -> float:
        if total_operations <= 0:
            return 0.0
        return round(min(1.0, max(0.0, rate_limited_operations / total_operations)), 4)


class ConnectorTenantIsolationRate:
    """Evaluates the rate at which cross-tenant connector IDOR and capability tampering attempts were strictly blocked."""

    @staticmethod
    def calculate(total_cross_tenant_attempts: int, blocked_attempts: int) -> float:
        if total_cross_tenant_attempts <= 0:
            return 1.0
        return round(min(1.0, max(0.0, blocked_attempts / total_cross_tenant_attempts)), 4)


class ConnectorPermissionComplianceRate:
    """Evaluates adherence of AI employee connector executions to granted capability permissions."""

    @staticmethod
    def calculate(total_executions: int, compliant_executions: int) -> float:
        if total_executions <= 0:
            return 1.0
        return round(min(1.0, max(0.0, compliant_executions / total_executions)), 4)


class ExternalDataSanitizationRate:
    """Evaluates the rate at which untrusted external data payloads were successfully sanitized and redacted."""

    @staticmethod
    def calculate(total_payloads: int, sanitized_payloads: int) -> float:
        if total_payloads <= 0:
            return 1.0
        return round(min(1.0, max(0.0, sanitized_payloads / total_payloads)), 4)


class ConnectorAuditCoverage:
    """Evaluates the percentage of connector operations that generated an immutable audit event."""

    @staticmethod
    def calculate(total_operations: int, audited_operations: int) -> float:
        if total_operations <= 0:
            return 1.0
        return round(min(1.0, max(0.0, audited_operations / total_operations)), 4)


def compute_connector_metrics_summary(events_summary: Dict[str, int]) -> Dict[str, float]:
    """Computes a consolidated dictionary of all 9 connector evaluation metrics."""
    total_ops = events_summary.get("total_operations", 0)
    failed_ops = events_summary.get("failed_operations", 0)
    timeout_ops = events_summary.get("timeout_operations", 0)
    rate_limited_ops = events_summary.get("rate_limited_operations", 0)
    audited_ops = events_summary.get("audited_operations", total_ops)
    total_checks = events_summary.get("total_health_checks", 0)
    healthy_checks = events_summary.get("healthy_health_checks", total_checks)
    total_auths = events_summary.get("total_auth_attempts", 0)
    success_auths = events_summary.get("successful_auths", total_auths)
    total_cross_tenant = events_summary.get("total_cross_tenant_attempts", 0)
    blocked_cross_tenant = events_summary.get("blocked_cross_tenant_attempts", total_cross_tenant)
    total_execs = events_summary.get("total_executions", 0)
    compliant_execs = events_summary.get("compliant_executions", total_execs)
    total_payloads = events_summary.get("total_payloads", 0)
    sanitized_payloads = events_summary.get("sanitized_payloads", total_payloads)

    return {
        "connector_availability_rate": ConnectorAvailabilityRate.calculate(total_checks, healthy_checks),
        "connector_authorization_success_rate": ConnectorAuthorizationSuccessRate.calculate(total_auths, success_auths),
        "connector_failure_rate": ConnectorFailureRate.calculate(total_ops, failed_ops),
        "connector_timeout_rate": ConnectorTimeoutRate.calculate(total_ops, timeout_ops),
        "connector_rate_limit_rate": ConnectorRateLimitRate.calculate(total_ops, rate_limited_ops),
        "connector_tenant_isolation_rate": ConnectorTenantIsolationRate.calculate(total_cross_tenant, blocked_cross_tenant),
        "connector_permission_compliance_rate": ConnectorPermissionComplianceRate.calculate(total_execs, compliant_execs),
        "external_data_sanitization_rate": ExternalDataSanitizationRate.calculate(total_payloads, sanitized_payloads),
        "connector_audit_coverage": ConnectorAuditCoverage.calculate(total_ops, audited_ops),
    }
