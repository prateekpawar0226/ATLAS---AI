from app.evaluation.answer import (
    calculate_fact_coverage,
    calculate_groundedness,
    calculate_answer_relevance,
    detect_unsupported_claims,
)
from app.evaluation.judge_interface import MockEvaluationJudge


def test_fact_coverage_metric():
    """Verify fact coverage metric calculation."""
    expected = ["24 paid vacation days", "annual leave"]

    # Full coverage
    full_answer = "All employees receive 24 paid vacation days as part of their annual leave entitlement."
    assert calculate_fact_coverage(expected, full_answer) == 1.0

    # Partial coverage (1 of 2)
    partial_answer = "You are entitled to annual leave according to company policy."
    assert calculate_fact_coverage(expected, partial_answer) == 0.5

    # Zero coverage
    zero_answer = "The weather is sunny today."
    assert calculate_fact_coverage(expected, zero_answer) == 0.0

    # Empty expected facts
    assert calculate_fact_coverage([], "Any answer") == 1.0


def test_groundedness_metric():
    """Verify groundedness estimation."""
    context = ["Travel expenses up to $500 per day do not require VP pre-approval."]

    # Grounded answer
    grounded_ans = "According to policy, travel expenses up to $500 per day do not require VP approval."
    score = calculate_groundedness(grounded_ans, context)
    assert score >= 0.7

    # Proper refusal when no context is provided
    refusal_ans = "I do not have access to that information as no company documentation is available."
    assert calculate_groundedness(refusal_ans, []) == 1.0


def test_answer_relevance_metric():
    """Verify question-answer relevance metric."""
    q = "What is the annual leave allowance for engineering staff?"
    a = "Engineering staff receive 24 days of annual leave allowance."
    assert calculate_answer_relevance(q, a) >= 0.7

    assert calculate_answer_relevance(q, "") == 0.0


def test_detect_unsupported_claims():
    """Verify detection of ungrounded quantitative assertions."""
    context = ["Standard working hours are 9am to 5pm."]

    # Unsupported claim with numbers not in context
    unsupported_ans = "Employees receive a $10000 bonus and 40 days of vacation."
    unsupported = detect_unsupported_claims(unsupported_ans, context)
    assert len(unsupported) > 0

    # Supported claim
    supported_ans = "Working hours are from 9am to 5pm."
    assert len(detect_unsupported_claims(supported_ans, context)) == 0


def test_mock_evaluation_judge():
    """Verify MockEvaluationJudge interface functionality."""
    judge = MockEvaluationJudge(default_score=0.95)
    res = judge.evaluate_response(
        question="What is the policy?",
        answer="The policy is clear.",
        expected_facts=["policy"],
        retrieved_context=["The policy is clear."],
    )
    assert res.relevance_score == 0.95
    assert res.groundedness_score == 0.95
    assert res.passed is True
