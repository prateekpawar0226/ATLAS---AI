"""Pydantic schemas for Guardrails, Security Events, and Human Review operations."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict


# ──────────────────────────────────────────────────────────────
# Standalone Evaluation Schemas
# ──────────────────────────────────────────────────────────────

class GuardrailInputEvaluationRequest(BaseModel):
    """Schema for evaluating an input text via guardrails."""
    content: str = Field(..., min_length=1, description="Text content to evaluate")
    employee_id: str = Field(..., description="ID of the AI Employee context")
    conversation_id: Optional[str] = Field(default=None, description="Optional conversation ID")
    task_id: Optional[str] = Field(default=None, description="Optional task ID")


class GuardrailOutputEvaluationRequest(BaseModel):
    """Schema for evaluating an output text via guardrails."""
    content: str = Field(..., min_length=1, description="Generated response content to evaluate")
    employee_id: str = Field(..., description="ID of the AI Employee context")
    conversation_id: Optional[str] = Field(default=None, description="Optional conversation ID")
    task_id: Optional[str] = Field(default=None, description="Optional task ID")


class GuardrailEvaluationResponse(BaseModel):
    """Result of a guardrail evaluation."""
    decision: str
    rule_id: str
    category: str
    confidence: float
    reason_safe: str
    sanitized_content: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# ──────────────────────────────────────────────────────────────
# Security Audit Event Schemas
# ──────────────────────────────────────────────────────────────

class GuardrailEventResponse(BaseModel):
    """Audit log item representing a security/guardrail evaluation event."""
    id: str
    event_type: str
    decision: str
    category: str
    rule_id: Optional[str] = None
    confidence: float
    reason_safe: Optional[str] = None
    employee_id: str
    conversation_id: Optional[str] = None
    task_id: Optional[str] = None
    sanitized_payload: Optional[Dict[str, Any]] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class GuardrailEventListResponse(BaseModel):
    """List response for security audit events."""
    events: List[GuardrailEventResponse] = Field(default_factory=list)
    total: int = 0


class GuardrailMetricsSummaryResponse(BaseModel):
    """System-wide guardrail and safety metrics summary."""
    total_evaluations: int
    blocked_count: int
    warning_count: int
    review_count: int
    block_rate: float
    warning_rate: float
    prompt_injections_detected: int
    secret_leakages_sanitized: int
    total_review_requests: int
    pending_reviews: int
    resolved_reviews: int


# ──────────────────────────────────────────────────────────────
# Human Review Queue Schemas
# ──────────────────────────────────────────────────────────────

class ReviewRequestResponse(BaseModel):
    """Response schema for a human review request item."""
    id: str
    employee_id: str
    conversation_id: Optional[str] = None
    task_id: Optional[str] = None
    step_id: Optional[str] = None
    category: str
    severity: str
    summary: str
    safe_context: Optional[Dict[str, Any]] = None
    status: str
    decision_reason: Optional[str] = None
    expires_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ReviewRequestListResponse(BaseModel):
    """List response for review requests."""
    reviews: List[ReviewRequestResponse] = Field(default_factory=list)
    total: int = 0


class ReviewDecisionRequest(BaseModel):
    """Schema for submitting a human review approval or rejection."""
    reason: Optional[str] = Field(default=None, max_length=500, description="Optional reviewer decision reason")
    reviewer: Optional[str] = Field(default="administrator", description="Reviewer identifier")
