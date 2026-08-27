"""Automated tests for Release Gate Engine, Check Scoring, and Readiness Scorecard."""

import pytest
from app.release.engine import (
    ReleaseGateEngine,
    ReleaseSeverity,
    CheckStatus,
    release_gate_engine,
)


def test_release_gate_evaluation_and_score():
    engine = ReleaseGateEngine()
    summary = engine.evaluate_all()

    assert summary.total_checks_count >= 15
    assert summary.passed_checks_count >= 13
    assert summary.overall_score >= 80
    assert summary.release_status in ("RELEASED", "BETA READY", "WARNINGS", "RELEASE WARNINGS")
    assert summary.is_beta_ready is True
    assert summary.critical_blockers_count == 0

    # Ensure all 15 check areas exist
    check_ids = {c.check_id for c in summary.checks}
    expected_ids = {
        "check_tests",
        "check_security",
        "check_tenant_isolation",
        "check_database",
        "check_backup",
        "check_restore",
        "check_ai_reliability",
        "check_connectors",
        "check_guardrails",
        "check_workflows",
        "check_performance",
        "check_frontend",
        "check_accessibility",
        "check_configuration",
        "check_observability",
    }
    assert expected_ids.issubset(check_ids)


def test_release_api_endpoint(client):
    response = client.get("/api/v1/release/readiness")
    assert response.status_code == 200
    data = response.json()

    assert "overall_score" in data
    assert "release_status" in data
    assert "checks" in data
    assert len(data["checks"]) >= 15
