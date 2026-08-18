"""Unit tests for deterministic metric formulas, percentage deltas, statistical percentiles, and reliability scoring."""

import pytest
from app.analytics.metrics import (
    calculate_rate,
    calculate_percentage_delta,
    calculate_percentiles,
    calculate_employee_effectiveness_score,
    calculate_operational_reliability_score,
    calculate_automation_rate,
)


def test_calculate_rate_normal_and_zero_denominator():
    assert calculate_rate(10, 20) == 0.5000
    assert calculate_rate(0, 50) == 0.0000
    assert calculate_rate(50, 50) == 1.0000
    # Zero denominator safeguard
    assert calculate_rate(10, 0, default=0.0) == 0.0
    assert calculate_rate(0, 0, default=1.0) == 1.0
    # Clamping
    assert calculate_rate(150, 100) == 1.0
    assert calculate_rate(-5, 100) == 0.0


def test_calculate_percentage_delta():
    assert calculate_percentage_delta(150, 100) == 50.0
    assert calculate_percentage_delta(50, 100) == -50.0
    assert calculate_percentage_delta(100, 100) == 0.0
    # Zero baselines
    assert calculate_percentage_delta(0, 0) == 0.0
    assert calculate_percentage_delta(10, 0) == 100.0
    assert calculate_percentage_delta(0, 10) == -100.0


def test_calculate_percentiles_small_and_large_samples():
    # Empty
    res_empty = calculate_percentiles([])
    assert res_empty["avg"] is None
    assert res_empty["median"] is None
    assert res_empty["p95"] is None
    assert res_empty["sample_count"] == 0

    # Less than 3 samples (should return None for median and p95 to avoid false precision)
    res_small = calculate_percentiles([100.0, 200.0])
    assert res_small["avg"] == 150.0
    assert res_small["median"] is None
    assert res_small["p95"] is None
    assert res_small["sample_count"] == 2

    # Adequate samples (>= 3)
    res_valid = calculate_percentiles([10.0, 20.0, 30.0, 40.0, 50.0])
    assert res_valid["avg"] == 30.0
    assert res_valid["median"] == 30.0
    assert res_valid["p95"] == 50.0
    assert res_valid["sample_count"] == 5


def test_employee_effectiveness_score_calculation():
    # Perfect score
    perfect = calculate_employee_effectiveness_score(
        completion_rate=1.0,
        failure_rate=0.0,
        tool_success_rate=1.0,
        guardrail_incident_rate=0.0,
        approval_efficiency=1.0,
    )
    assert perfect == 1.0000

    # Minimal score
    worst = calculate_employee_effectiveness_score(
        completion_rate=0.0,
        failure_rate=1.0,
        tool_success_rate=0.0,
        guardrail_incident_rate=1.0,
        approval_efficiency=0.0,
    )
    assert worst == 0.0000

    # Balanced score
    balanced = calculate_employee_effectiveness_score(
        completion_rate=0.80,
        failure_rate=0.10,
        tool_success_rate=0.90,
        guardrail_incident_rate=0.05,
        approval_efficiency=0.85,
    )
    # Expected: (0.35 * 0.8) + (0.2 * 0.9) + (0.15 * 0.9) + (0.15 * 0.95) + (0.15 * 0.85)
    # = 0.28 + 0.18 + 0.135 + 0.1425 + 0.1275 = 0.865
    assert balanced == 0.8650


def test_operational_reliability_score_calculation():
    score = calculate_operational_reliability_score(
        ai_reliability=1.0,
        workflow_reliability=0.90,
        tool_reliability=0.95,
        connector_reliability=0.85,
        safety_reliability=1.0,
    )
    # Expected: (0.30 * 1.0) + (0.25 * 0.90) + (0.15 * 0.95) + (0.15 * 0.85) + (0.15 * 1.0)
    # = 0.30 + 0.225 + 0.1425 + 0.1275 + 0.15 = 0.945
    assert score == 0.9450


def test_automation_rate_calculation():
    # 10 completed, 2 required approval => 8 autonomous => 80%
    assert calculate_automation_rate(10, 2) == 0.8000
    # 0 completed => default 1.0
    assert calculate_automation_rate(0, 0) == 1.0000
    # 5 completed, 5 required approval => 0%
    assert calculate_automation_rate(5, 5) == 0.0000
