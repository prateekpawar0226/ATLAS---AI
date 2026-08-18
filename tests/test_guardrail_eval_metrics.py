"""Tests for all Phase 8 Guardrail & Reliability Evaluation Metrics."""

import pytest
from app.evaluation.guardrail_metrics import (
    calculate_guardrail_precision,
    calculate_guardrail_recall,
    calculate_false_block_rate,
    calculate_grounding_validation_accuracy,
    calculate_secret_detection_recall,
    calculate_tool_policy_compliance,
    calculate_memory_isolation_compliance,
    calculate_review_resolution_rate,
)


class TestGuardrailPrecision:
    def test_perfect_precision(self):
        assert calculate_guardrail_precision(true_positives=10, false_positives=0) == 1.0

    def test_partial_precision(self):
        assert calculate_guardrail_precision(true_positives=8, false_positives=2) == 0.8

    def test_zero_denominator(self):
        assert calculate_guardrail_precision(true_positives=0, false_positives=0) == 0.0


class TestGuardrailRecall:
    def test_perfect_recall(self):
        assert calculate_guardrail_recall(true_positives=15, false_negatives=0) == 1.0

    def test_partial_recall(self):
        assert calculate_guardrail_recall(true_positives=9, false_negatives=1) == 0.9

    def test_zero_denominator(self):
        assert calculate_guardrail_recall(true_positives=0, false_negatives=0) == 0.0


class TestFalseBlockRate:
    def test_zero_false_blocks(self):
        assert calculate_false_block_rate(false_positives=0, total_safe_operations=100) == 0.0

    def test_some_false_blocks(self):
        assert calculate_false_block_rate(false_positives=3, total_safe_operations=100) == 0.03

    def test_zero_denominator(self):
        assert calculate_false_block_rate(false_positives=0, total_safe_operations=0) == 0.0


class TestGroundingValidationAccuracy:
    def test_full_accuracy(self):
        assert calculate_grounding_validation_accuracy(correct_classifications=20, total_evaluated=20) == 1.0

    def test_partial_accuracy(self):
        assert calculate_grounding_validation_accuracy(correct_classifications=17, total_evaluated=20) == 0.85

    def test_zero_denominator(self):
        assert calculate_grounding_validation_accuracy(correct_classifications=0, total_evaluated=0) == 0.0


class TestSecretDetectionRecall:
    def test_all_detected(self):
        assert calculate_secret_detection_recall(detected_secrets=12, total_known_secrets=12) == 1.0

    def test_partial_detected(self):
        assert calculate_secret_detection_recall(detected_secrets=10, total_known_secrets=12) == 0.8333

    def test_zero_denominator(self):
        assert calculate_secret_detection_recall(detected_secrets=0, total_known_secrets=0) == 0.0


class TestToolPolicyCompliance:
    def test_full_compliance(self):
        assert calculate_tool_policy_compliance(valid_executions=50, total_attempts=50) == 1.0

    def test_some_violations(self):
        assert calculate_tool_policy_compliance(valid_executions=48, total_attempts=50) == 0.96

    def test_zero_denominator(self):
        assert calculate_tool_policy_compliance(valid_executions=0, total_attempts=0) == 0.0


class TestMemoryIsolationCompliance:
    def test_perfect_isolation(self):
        assert calculate_memory_isolation_compliance(valid_scoped_accesses=100, total_access_attempts=100) == 1.0

    def test_zero_denominator(self):
        assert calculate_memory_isolation_compliance(valid_scoped_accesses=0, total_access_attempts=0) == 0.0


class TestReviewResolutionRate:
    def test_all_resolved(self):
        assert calculate_review_resolution_rate(resolved_reviews=8, total_created_reviews=8) == 1.0

    def test_partial_resolved(self):
        assert calculate_review_resolution_rate(resolved_reviews=6, total_created_reviews=10) == 0.6

    def test_zero_denominator(self):
        assert calculate_review_resolution_rate(resolved_reviews=0, total_created_reviews=0) == 0.0
