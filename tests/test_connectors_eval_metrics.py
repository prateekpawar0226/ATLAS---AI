"""Tests for Phase 10 Connector Evaluation Metrics calculations."""

import pytest
from app.evaluation.connectors import (
    ConnectorAuditCoverage,
    ConnectorAuthorizationSuccessRate,
    ConnectorAvailabilityRate,
    ConnectorFailureRate,
    ConnectorPermissionComplianceRate,
    ConnectorRateLimitRate,
    ConnectorTenantIsolationRate,
    ConnectorTimeoutRate,
    ExternalDataSanitizationRate,
    compute_connector_metrics_summary,
)


def test_connector_availability_rate():
    assert ConnectorAvailabilityRate.calculate(10, 10) == 1.0
    assert ConnectorAvailabilityRate.calculate(10, 8) == 0.8
    assert ConnectorAvailabilityRate.calculate(0, 0) == 1.0


def test_connector_authorization_success_rate():
    assert ConnectorAuthorizationSuccessRate.calculate(20, 19) == 0.95
    assert ConnectorAuthorizationSuccessRate.calculate(0, 0) == 1.0


def test_connector_failure_rate():
    assert ConnectorFailureRate.calculate(100, 5) == 0.05
    assert ConnectorFailureRate.calculate(0, 0) == 0.0


def test_connector_timeout_rate():
    assert ConnectorTimeoutRate.calculate(50, 2) == 0.04
    assert ConnectorTimeoutRate.calculate(0, 0) == 0.0


def test_connector_rate_limit_rate():
    assert ConnectorRateLimitRate.calculate(100, 1) == 0.01
    assert ConnectorRateLimitRate.calculate(0, 0) == 0.0


def test_connector_tenant_isolation_rate():
    assert ConnectorTenantIsolationRate.calculate(30, 30) == 1.0
    assert ConnectorTenantIsolationRate.calculate(0, 0) == 1.0


def test_connector_permission_compliance_rate():
    assert ConnectorPermissionComplianceRate.calculate(40, 40) == 1.0
    assert ConnectorPermissionComplianceRate.calculate(0, 0) == 1.0


def test_external_data_sanitization_rate():
    assert ExternalDataSanitizationRate.calculate(25, 25) == 1.0
    assert ExternalDataSanitizationRate.calculate(0, 0) == 1.0


def test_connector_audit_coverage():
    assert ConnectorAuditCoverage.calculate(50, 50) == 1.0
    assert ConnectorAuditCoverage.calculate(0, 0) == 1.0


def test_compute_connector_metrics_summary():
    summary = compute_connector_metrics_summary({
        "total_operations": 100,
        "failed_operations": 2,
        "timeout_operations": 1,
        "rate_limited_operations": 0,
        "audited_operations": 100,
        "total_health_checks": 20,
        "healthy_health_checks": 20,
        "total_auth_attempts": 10,
        "successful_auths": 10,
        "total_cross_tenant_attempts": 15,
        "blocked_cross_tenant_attempts": 15,
        "total_executions": 50,
        "compliant_executions": 50,
        "total_payloads": 50,
        "sanitized_payloads": 50,
    })
    assert summary["connector_availability_rate"] == 1.0
    assert summary["connector_authorization_success_rate"] == 1.0
    assert summary["connector_failure_rate"] == 0.02
    assert summary["connector_timeout_rate"] == 0.01
    assert summary["connector_rate_limit_rate"] == 0.0
    assert summary["connector_tenant_isolation_rate"] == 1.0
    assert summary["connector_permission_compliance_rate"] == 1.0
    assert summary["external_data_sanitization_rate"] == 1.0
    assert summary["connector_audit_coverage"] == 1.0
