"""Unit tests for Phase 12 SaaS evaluation benchmark metrics."""

from app.evaluation.saas import (
    QuotaEnforcementAccuracy,
    UsageAccountingAccuracy,
    DuplicateEventProtectionRate,
    QuotaTenantIsolationRate,
    PlanAuthorizationComplianceRate,
    EntitlementEnforcementRate,
    ConcurrentQuotaSafetyRate,
    UsageAPIAuthorizationRate,
    SaaSAuditCoverage,
    UsageDataLeakageRate,
)


def test_saas_evaluation_metrics():
    """Verify mathematical computation of all 10 Phase 12 evaluation metrics."""
    assert QuotaEnforcementAccuracy.calculate(100, 100) == 1.0
    assert QuotaEnforcementAccuracy.calculate(100, 95) == 0.95

    assert UsageAccountingAccuracy.calculate(500.0, 500.0) == 1.0
    assert UsageAccountingAccuracy.calculate(500.0, 490.0) == 0.98

    assert DuplicateEventProtectionRate.calculate(50, 50) == 1.0
    assert DuplicateEventProtectionRate.calculate(50, 48) == 0.96

    assert QuotaTenantIsolationRate.calculate(20, 20) == 1.0
    assert PlanAuthorizationComplianceRate.calculate(30, 30) == 1.0
    assert EntitlementEnforcementRate.calculate(40, 40) == 1.0

    assert ConcurrentQuotaSafetyRate.calculate(0.0) == 1.0
    assert ConcurrentQuotaSafetyRate.calculate(5.0) == 0.0

    assert UsageAPIAuthorizationRate.calculate(25, 25) == 1.0
    assert SaaSAuditCoverage.calculate(10, 10) == 1.0
    assert UsageDataLeakageRate.calculate(100, 0) == 0.0
