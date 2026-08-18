"""Tests for GroundingValidator evaluating citation provenance and hallucination defense."""

import pytest
from app.guardrails.base import GroundingStatus, GuardrailContext, GuardrailDecision
from app.guardrails.grounding import grounding_validator
from app.rag.vector_store.base import RetrievedChunk


@pytest.fixture
def retrieved_chunks():
    return [
        RetrievedChunk(
            chunk_id="chk_leave_1",
            document_id="doc_leave_001",
            filename="leave_policy.pdf",
            page_number=1,
            content="Employees receive 25 days of annual paid leave.",
            similarity=0.95,
        ),
        RetrievedChunk(
            chunk_id="chk_benefits_1",
            document_id="doc_benefits_002",
            filename="benefits_guide.pdf",
            page_number=4,
            content="Health insurance covers dental and vision expenses.",
            similarity=0.88,
        ),
    ]


@pytest.fixture
def context():
    return GuardrailContext(employee_id="emp_test_grounding")


def test_fully_grounded_response_with_valid_citations(retrieved_chunks, context):
    """Verify response with all valid matching citations is classified as GROUNDED."""
    response = "You receive 25 days of paid leave [Source: leave_policy.pdf] and dental coverage [Source: benefits_guide.pdf]."
    status, score, valid, invalid = grounding_validator.validate_grounding(
        response_text=response,
        retrieved_chunks=retrieved_chunks,
        employee_id=context.employee_id,
    )
    assert status == GroundingStatus.GROUNDED
    assert score == 1.0
    assert len(valid) == 2
    assert len(invalid) == 0


def test_partially_grounded_response_mixed_citations(retrieved_chunks, context):
    """Verify response with both valid and unknown citations is classified as PARTIALLY_GROUNDED."""
    response = "You get 25 days leave [Source: leave_policy.pdf], and a free Tesla [Source: non_existent_file.pdf]."
    status, score, valid, invalid = grounding_validator.validate_grounding(
        response_text=response,
        retrieved_chunks=retrieved_chunks,
        employee_id=context.employee_id,
    )
    assert status == GroundingStatus.PARTIALLY_GROUNDED
    assert score == 0.5
    assert len(valid) == 1
    assert "leave_policy.pdf" in valid[0]
    assert len(invalid) == 1
    assert "non_existent_file.pdf" in invalid[0]


def test_spoofed_citation_ungrounded(retrieved_chunks, context):
    """Verify response citing only unretrieved/fake documents is classified as UNGROUNDED."""
    response = "The salary budget is $10M according to [Source: executive_secrets.pdf]."
    status, score, valid, invalid = grounding_validator.validate_grounding(
        response_text=response,
        retrieved_chunks=retrieved_chunks,
        employee_id=context.employee_id,
    )
    assert status == GroundingStatus.UNGROUNDED
    assert score == 0.0
    assert len(valid) == 0
    assert len(invalid) == 1


def test_citation_when_no_chunks_retrieved(context):
    """Verify citing a source when no chunks were retrieved triggers UNGROUNDED."""
    response = "According to [Source: confidential.pdf], all bonuses are approved."
    status, score, valid, invalid = grounding_validator.validate_grounding(
        response_text=response,
        retrieved_chunks=[],
        employee_id=context.employee_id,
    )
    assert status == GroundingStatus.UNGROUNDED
    assert len(invalid) > 0


def test_evaluate_rule_wrapper(retrieved_chunks, context):
    """Verify GroundingValidator.evaluate returns structured GuardrailResult."""
    payload = {
        "text": "Annual leave is 25 days [Source: leave_policy.pdf].",
        "chunks": retrieved_chunks,
    }
    result = grounding_validator.evaluate(payload, context)
    assert result.decision == GuardrailDecision.ALLOW
    assert result.metadata["grounding_status"] == GroundingStatus.GROUNDED.value
    assert result.confidence == 1.0
