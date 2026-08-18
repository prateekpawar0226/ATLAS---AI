"""Unit tests for Phase 11 deterministic evaluation metrics."""

import pytest
from app.evaluation.analytics import (
    AnalyticsQuerySuccessRate,
    AnalyticsTenantIsolationRate,
    AnalyticsPermissionComplianceRate,
    MetricCalculationAccuracy,
    InsightPrecision,
    ExportAuthorizationCompliance,
    AnalyticsDataLeakageRate,
    DashboardAPILatency,
)


def test_analytics_eval_metrics_calculations():
    # Success rate
    assert AnalyticsQuerySuccessRate.calculate(100, 99) == 0.99
    assert AnalyticsQuerySuccessRate.calculate(0, 0) == 1.0

    # Tenant isolation rate (100% target)
    assert AnalyticsTenantIsolationRate.calculate(25, 25) == 1.0
    assert AnalyticsTenantIsolationRate.calculate(25, 24) == 0.96

    # Permission compliance rate
    assert AnalyticsPermissionComplianceRate.calculate(50, 50) == 1.0

    # Metric calculation accuracy
    assert MetricCalculationAccuracy.calculate(20, 20) == 1.0

    # Insight precision
    assert InsightPrecision.calculate(10, 9) == 0.90

    # Export compliance
    assert ExportAuthorizationCompliance.calculate(15, 15) == 1.0

    # Data leakage rate (0.0% target)
    assert AnalyticsDataLeakageRate.calculate(50, 0) == 0.0
    assert AnalyticsDataLeakageRate.calculate(50, 1) == 0.02

    # Dashboard latency percentiles
    latency_res = DashboardAPILatency.calculate([12.0, 15.0, 18.0, 25.0, 45.0])
    assert latency_res["avg"] == 23.0
    assert latency_res["median"] == 18.0
    assert latency_res["p95"] == 45.0
