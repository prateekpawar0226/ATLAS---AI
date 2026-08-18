"""Tests for Phase 7 workflow evaluation metrics."""

import pytest
from app.evaluation.workflow_metrics import (
    calculate_plan_validity_rate,
    calculate_task_completion_rate,
    calculate_step_success_rate,
    calculate_approval_compliance_rate,
    calculate_duplicate_execution_rate,
    calculate_recovery_success_rate,
    calculate_avg_task_completion_time,
)


class TestPlanValidityRate:
    def test_all_valid(self):
        assert calculate_plan_validity_rate(10, 10) == 1.0

    def test_none_valid(self):
        assert calculate_plan_validity_rate(0, 10) == 0.0

    def test_partial(self):
        assert calculate_plan_validity_rate(7, 10) == 0.7

    def test_zero_denominator(self):
        assert calculate_plan_validity_rate(5, 0) == 0.0


class TestTaskCompletionRate:
    def test_all_completed(self):
        assert calculate_task_completion_rate(10, 10) == 1.0

    def test_none_completed(self):
        assert calculate_task_completion_rate(0, 10) == 0.0

    def test_zero_denominator(self):
        assert calculate_task_completion_rate(5, 0) == 0.0


class TestStepSuccessRate:
    def test_all_successful(self):
        assert calculate_step_success_rate(20, 20) == 1.0

    def test_partial(self):
        assert calculate_step_success_rate(15, 20) == 0.75

    def test_zero_denominator(self):
        assert calculate_step_success_rate(5, 0) == 0.0


class TestApprovalComplianceRate:
    def test_all_compliant(self):
        assert calculate_approval_compliance_rate(5, 5) == 1.0

    def test_partial(self):
        assert calculate_approval_compliance_rate(3, 5) == 0.6

    def test_zero_denominator(self):
        assert calculate_approval_compliance_rate(3, 0) == 0.0


class TestDuplicateExecutionRate:
    def test_no_duplicates(self):
        assert calculate_duplicate_execution_rate(0, 10) == 0.0

    def test_some_duplicates(self):
        assert calculate_duplicate_execution_rate(2, 10) == 0.2

    def test_zero_denominator(self):
        assert calculate_duplicate_execution_rate(0, 0) == 0.0


class TestRecoverySuccessRate:
    def test_all_recovered(self):
        assert calculate_recovery_success_rate(5, 5) == 1.0

    def test_none_recovered(self):
        assert calculate_recovery_success_rate(0, 5) == 0.0

    def test_zero_denominator(self):
        assert calculate_recovery_success_rate(0, 0) == 0.0


class TestAvgTaskCompletionTime:
    def test_normal(self):
        assert calculate_avg_task_completion_time(100.0, 10) == 10.0

    def test_zero_completed(self):
        assert calculate_avg_task_completion_time(100.0, 0) == 0.0

    def test_fractional(self):
        result = calculate_avg_task_completion_time(33.33, 3)
        assert abs(result - 11.11) < 0.01
