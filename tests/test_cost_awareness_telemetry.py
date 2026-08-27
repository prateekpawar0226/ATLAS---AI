"""Automated tests for Cost Awareness and Resource Telemetry."""

import pytest
from app.observability.cost import CostTelemetryCollector


def test_cost_telemetry_token_estimation_and_pricing():
    collector = CostTelemetryCollector()
    collector.reset_all()

    # Record sample usage: 400 char prompt (~100 tokens), 800 char response (~200 tokens)
    collector.record_ai_usage(
        organization_id="org_test_123",
        prompt_text="A" * 400,
        completion_text="B" * 800,
        employee_id="emp_aria_1",
    )

    collector.record_task_execution("org_test_123", successful=True)
    collector.record_connector_operation("org_test_123")

    summary = collector.get_organization_cost_summary("org_test_123")
    assert summary["organization_id"] == "org_test_123"
    assert summary["is_estimate"] is True
    assert summary["usage"]["ai_requests"] == 1
    assert summary["usage"]["estimated_prompt_tokens"] == 100
    assert summary["usage"]["estimated_completion_tokens"] == 200
    assert summary["usage"]["total_estimated_tokens"] == 300
    assert summary["estimated_costs"]["total_cost_usd"] > 0.0

    emp_summary = collector.get_employee_cost_summary("emp_aria_1")
    assert emp_summary["employee_id"] == "emp_aria_1"
    assert emp_summary["usage"]["total_estimated_tokens"] == 300
