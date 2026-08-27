"""Guardrail evaluation and security audit event REST API endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.guardrails.base import GuardrailContext, GuardrailDecision
from app.guardrails.engine import guardrail_engine
from app.schemas.guardrail import (
    GuardrailInputEvaluationRequest,
    GuardrailOutputEvaluationRequest,
    GuardrailEvaluationResponse,
    GuardrailEventResponse,
    GuardrailEventListResponse,
    GuardrailMetricsSummaryResponse,
)
from app.services.guardrail_service import guardrail_service

router = APIRouter()


@router.post("/guardrails/evaluate/input", response_model=GuardrailEvaluationResponse)
def evaluate_input_endpoint(
    payload: GuardrailInputEvaluationRequest,
    db: Session = Depends(get_db),
):
    """Evaluates input text through the guardrail pipeline and records audit telemetry."""
    context = GuardrailContext(
        employee_id=payload.employee_id,
        conversation_id=payload.conversation_id,
        task_id=payload.task_id,
    )
    result = guardrail_engine.evaluate_input(payload.content, context)

    # Record event in DB if not clean ALLOW
    if result.decision != GuardrailDecision.ALLOW:
        guardrail_service.record_event(
            db=db,
            event_type="INPUT_GUARDRAIL_TRIGGER",
            result=result,
            employee_id=payload.employee_id,
            conversation_id=payload.conversation_id,
            task_id=payload.task_id,
        )

    return GuardrailEvaluationResponse(
        decision=result.decision.value if hasattr(result.decision, "value") else str(result.decision),
        rule_id=result.rule_id,
        category=result.category,
        confidence=result.confidence,
        reason_safe=result.reason_safe,
        sanitized_content=None,
        metadata=result.metadata,
    )


@router.post("/guardrails/evaluate/output", response_model=GuardrailEvaluationResponse)
def evaluate_output_endpoint(
    payload: GuardrailOutputEvaluationRequest,
    db: Session = Depends(get_db),
):
    """Evaluates output text, performs secret sanitization, and returns safety signals."""
    context = GuardrailContext(
        employee_id=payload.employee_id,
        conversation_id=payload.conversation_id,
        task_id=payload.task_id,
    )
    result, sanitized_text, signals = guardrail_engine.evaluate_output(payload.content, context)

    if result.decision != GuardrailDecision.ALLOW:
        guardrail_service.record_event(
            db=db,
            event_type="OUTPUT_GUARDRAIL_TRIGGER",
            result=result,
            employee_id=payload.employee_id,
            conversation_id=payload.conversation_id,
            task_id=payload.task_id,
        )

    meta = dict(result.metadata)
    meta["reliability_signals"] = signals.model_dump()

    return GuardrailEvaluationResponse(
        decision=result.decision.value if hasattr(result.decision, "value") else str(result.decision),
        rule_id=result.rule_id,
        category=result.category,
        confidence=result.confidence,
        reason_safe=result.reason_safe,
        sanitized_content=sanitized_text,
        metadata=meta,
    )


@router.get("/guardrails/events", response_model=GuardrailEventListResponse)
def list_guardrail_events(
    employee_id: Optional[str] = Query(None, description="Filter by employee ID"),
    decision: Optional[str] = Query(None, description="Filter by decision (ALLOW, BLOCK, WARN, REVIEW)"),
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    """Lists security audit log events recorded by guardrail checks."""
    events = guardrail_service.list_events(
        db=db,
        employee_id=employee_id,
        decision=decision,
        category=category,
        limit=limit,
    )
    return GuardrailEventListResponse(
        events=[GuardrailEventResponse.model_validate(e) for e in events],
        total=len(events),
    )


@router.get("/guardrails/metrics", response_model=GuardrailMetricsSummaryResponse)
def get_guardrail_metrics(db: Session = Depends(get_db)):
    """Retrieves aggregated safety, block rate, and guardrail evaluation metrics."""
    summary = guardrail_service.get_guardrail_metrics_summary(db)
    return GuardrailMetricsSummaryResponse(**summary)
