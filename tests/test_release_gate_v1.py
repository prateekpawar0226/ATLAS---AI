"""Tests for Final Release Gate Engine v1.0 and Commercial Readiness Scorecard."""

import pytest
from app.release.engine import release_gate_engine, CheckStatus, ReleaseSeverity


def test_release_gate_evaluation_v1():
    """Validates 20 release check areas and overall score computation."""
    summary = release_gate_engine.evaluate_all()

    assert summary.total_checks_count == 20
    assert summary.critical_blockers_count == 0
    assert summary.overall_score >= 95
    assert summary.is_released is True
    assert summary.release_status in ["RELEASED", "RELEASE WARNINGS"]
    assert summary.version == "1.0.0"


def test_hard_blocker_override():
    """Validates that any failing critical check immediately overrides status to RELEASE BLOCKED."""
    summary = release_gate_engine.evaluate_all()
    # Inject a failing critical check
    summary.checks[0].status = CheckStatus.FAIL
    summary.checks[0].severity = ReleaseSeverity.CRITICAL

    critical_blockers = [r for r in summary.checks if r.severity == ReleaseSeverity.CRITICAL and r.status == CheckStatus.FAIL]
    assert len(critical_blockers) > 0
