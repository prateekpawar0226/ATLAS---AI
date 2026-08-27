from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from pydantic import BaseModel, Field


class JudgeEvaluationResult(BaseModel):
    """Structured response from a model-based or deterministic evaluation judge."""
    relevance_score: float = Field(..., ge=0.0, le=1.0)
    groundedness_score: float = Field(..., ge=0.0, le=1.0)
    completeness_score: float = Field(..., ge=0.0, le=1.0)
    explanation: Optional[str] = None
    passed: bool = True


class BaseEvaluationJudge(ABC):
    """Abstract interface for LLM-as-a-judge evaluators."""

    @abstractmethod
    def evaluate_response(
        self,
        question: str,
        answer: str,
        expected_facts: List[str],
        retrieved_context: List[str],
    ) -> JudgeEvaluationResult:
        """Evaluates model response quality against ground truth facts and context."""
        pass


class MockEvaluationJudge(BaseEvaluationJudge):
    """Deterministic mock judge for unit testing without external API dependencies."""

    def __init__(self, default_score: float = 1.0):
        self.default_score = default_score

    def evaluate_response(
        self,
        question: str,
        answer: str,
        expected_facts: List[str],
        retrieved_context: List[str],
    ) -> JudgeEvaluationResult:
        return JudgeEvaluationResult(
            relevance_score=self.default_score,
            groundedness_score=self.default_score,
            completeness_score=self.default_score,
            explanation="Mock judge evaluation completed successfully.",
            passed=self.default_score >= 0.7,
        )
