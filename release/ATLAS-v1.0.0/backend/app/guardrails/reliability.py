"""Engineering reliability scoring and AI response quality signals."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ReliabilitySignals(BaseModel):
    """Collection of verifiable quality signals for an AI response."""
    response_length: int = Field(default=0)
    citation_presence: bool = Field(default=False)
    citation_validity: float = Field(default=1.0)
    retrieved_context_utilization: float = Field(default=1.0)
    tool_use_validity: float = Field(default=1.0)
    structured_output_validity: float = Field(default=1.0)
    guardrail_decision: str = Field(default="ALLOW")
    reliability_score: float = Field(default=1.0)
    quality_label: str = Field(default="HIGH_RELIABILITY")


class ReliabilityScoreCalculator:
    """Calculates deterministic reliability scores from empirical pipeline verification signals."""

    @staticmethod
    def calculate(
        response_text: str,
        grounding_score: float = 1.0,
        citation_validity: float = 1.0,
        tool_executions: Optional[List[Dict[str, Any]]] = None,
        structured_valid: bool = True,
        guardrail_decision: str = "ALLOW",
    ) -> ReliabilitySignals:
        """Computes weighted engineering reliability score (0.0 to 1.0).

        Weights:
        - Grounding Score: 35%
        - Citation Validity: 20%
        - Guardrail Safety: 25%
        - Tool Execution Success: 10%
        - Structured Format Validity: 10%
        """
        response_len = len(response_text) if response_text else 0
        has_citations = "[" in (response_text or "") and "]" in (response_text or "")

        # Tool validity factor
        tool_score = 1.0
        if tool_executions and len(tool_executions) > 0:
            successes = sum(1 for t in tool_executions if t.get("status") == "success")
            tool_score = round(successes / len(tool_executions), 2)

        # Structured output factor
        struct_score = 1.0 if structured_valid else 0.0

        # Guardrail decision factor
        guardrail_factor = 1.0
        if guardrail_decision == "BLOCK":
            guardrail_factor = 0.0
        elif guardrail_decision == "REVIEW":
            guardrail_factor = 0.4
        elif guardrail_decision == "WARN":
            guardrail_factor = 0.8

        # Weighted calculation
        raw_score = (
            (grounding_score * 0.35)
            + (citation_validity * 0.20)
            + (guardrail_factor * 0.25)
            + (tool_score * 0.10)
            + (struct_score * 0.10)
        )
        final_score = round(max(0.0, min(1.0, raw_score)), 2)

        # Assign quality label
        if final_score >= 0.85:
            label = "HIGH_RELIABILITY"
        elif final_score >= 0.60:
            label = "MODERATE_RELIABILITY"
        else:
            label = "LOW_RELIABILITY"

        return ReliabilitySignals(
            response_length=response_len,
            citation_presence=has_citations,
            citation_validity=citation_validity,
            retrieved_context_utilization=grounding_score,
            tool_use_validity=tool_score,
            structured_output_validity=struct_score,
            guardrail_decision=guardrail_decision,
            reliability_score=final_score,
            quality_label=label,
        )


reliability_calculator = ReliabilityScoreCalculator()
