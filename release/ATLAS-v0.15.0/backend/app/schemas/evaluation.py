from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class EvaluationCaseBase(BaseModel):
    category: str = Field(..., description="Evaluation category, e.g., knowledge_lookup, calculator_usage")
    difficulty: str = Field("medium", description="Difficulty level: easy, medium, hard")
    question: str = Field(..., description="The user prompt or benchmark question")
    expected_answer_facts: List[str] = Field(default_factory=list, description="Key factual assertions expected in output")
    expected_sources: List[str] = Field(default_factory=list, description="Expected source document filenames")
    expected_tools: List[str] = Field(default_factory=list, description="Expected tool names to be invoked")
    employee_id: Optional[str] = None


class EvaluationCaseCreate(EvaluationCaseBase):
    pass


class EvaluationCaseResponse(EvaluationCaseBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    active: bool
    created_at: datetime
    updated_at: datetime


class EvaluationCaseListResponse(BaseModel):
    cases: List[EvaluationCaseResponse]
    total_cases: int


class EvaluationRunCreate(BaseModel):
    dataset_name: str = "synthetic_v1"


class EvaluationCaseResultResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    run_id: str
    case_id: Optional[str] = None
    question: str
    actual_answer: str
    expected_facts: List[str]
    retrieved_sources: List[str]
    actual_tools: List[str]
    metrics: Dict[str, Any]
    passed: bool
    latency_ms: float
    error_message: Optional[str] = None
    created_at: datetime


class EvaluationCaseResultListResponse(BaseModel):
    results: List[EvaluationCaseResultResponse]
    total_results: int


class EvaluationRunResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    dataset_name: str
    total_cases: int
    passed_cases: int
    failed_cases: int
    status: str
    metrics: Dict[str, Any]
    started_at: datetime
    completed_at: Optional[datetime] = None


class EvaluationRunListResponse(BaseModel):
    runs: List[EvaluationRunResponse]
    total_runs: int


class EvaluationMetricsSummaryResponse(BaseModel):
    has_run: bool
    run_id: Optional[str] = None
    completed_at: Optional[str] = None
    passed_cases: Optional[int] = 0
    failed_cases: Optional[int] = 0
    hit_at_k: float = 0.0
    source_recall: float = 0.0
    retrieval_precision: float = 0.0
    mrr: float = 0.0
    fact_coverage: float = 0.0
    groundedness: float = 0.0
    answer_relevance: float = 0.0
    tool_selection_accuracy: float = 0.0
    tool_success_rate: float = 0.0
    avg_latency_ms: float = 0.0
