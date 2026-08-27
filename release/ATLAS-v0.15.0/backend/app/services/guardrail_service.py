"""Service managing guardrail audit event logging and human review request queues."""

import uuid
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.core.config import settings
from app.core.logging import logger
from app.models.guardrail import GuardrailEvent, ReviewRequest
from app.models.employee import Employee
from app.guardrails.base import GuardrailResult, GuardrailDecision


class GuardrailService:
    """Manages persistence of security audit events and human review workflows."""

    # ──────────────────────────────────────────────────────────
    # Audit Event Logging
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def record_event(
        db: Session,
        event_type: str,
        result: GuardrailResult,
        employee_id: str,
        conversation_id: Optional[str] = None,
        task_id: Optional[str] = None,
        sanitized_payload: Optional[Dict[str, Any]] = None,
        organization_id: Optional[str] = None,
    ) -> GuardrailEvent:
        """Persists a guardrail audit log event."""
        final_org_id = organization_id
        if not final_org_id:
            emp = db.query(Employee).filter(Employee.id == employee_id).first()
            if emp:
                final_org_id = emp.organization_id

        event = GuardrailEvent(
            organization_id=final_org_id,
            event_type=event_type,
            decision=result.decision.value if isinstance(result.decision, GuardrailDecision) else str(result.decision),
            category=result.category,
            rule_id=result.rule_id,
            confidence=result.confidence,
            reason_safe=result.reason_safe,
            employee_id=employee_id,
            conversation_id=conversation_id,
            task_id=task_id,
            sanitized_payload=sanitized_payload or result.metadata,
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        logger.info(
            "GuardrailEvent recorded [id=%s, type=%s, decision=%s, employee=%s, org=%s]",
            event.id,
            event_type,
            event.decision,
            employee_id,
            final_org_id,
        )
        return event

    @staticmethod
    def list_events(
        db: Session,
        employee_id: Optional[str] = None,
        decision: Optional[str] = None,
        category: Optional[str] = None,
        limit: int = 100,
        organization_id: Optional[str] = None,
    ) -> List[GuardrailEvent]:
        """Lists security audit events with optional filters."""
        query = db.query(GuardrailEvent)
        if organization_id:
            query = query.filter(GuardrailEvent.organization_id == organization_id)
        if employee_id:
            query = query.filter(GuardrailEvent.employee_id == employee_id)
        if decision:
            query = query.filter(GuardrailEvent.decision == decision)
        if category:
            query = query.filter(GuardrailEvent.category == category)
        return query.order_by(GuardrailEvent.created_at.desc()).limit(limit).all()

    # ──────────────────────────────────────────────────────────
    # Human Review Queue Management
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def create_review_request(
        db: Session,
        employee_id: str,
        category: str,
        summary: str,
        severity: str = "MEDIUM",
        conversation_id: Optional[str] = None,
        task_id: Optional[str] = None,
        step_id: Optional[str] = None,
        safe_context: Optional[Dict[str, Any]] = None,
        organization_id: Optional[str] = None,
    ) -> ReviewRequest:
        """Creates a pending human review request."""
        query = db.query(Employee).filter(Employee.id == employee_id)
        if organization_id:
            query = query.filter(Employee.organization_id == organization_id)
        employee = query.first()
        if not employee:
            raise ValueError(f"Employee '{employee_id}' not found.")

        final_org_id = organization_id or employee.organization_id
        expires_at = datetime.now(timezone.utc) + timedelta(hours=settings.REVIEW_EXPIRATION_HOURS)

        review = ReviewRequest(
            organization_id=final_org_id,
            employee_id=employee_id,
            conversation_id=conversation_id,
            task_id=task_id,
            step_id=step_id,
            category=category,
            severity=severity,
            summary=summary,
            safe_context=safe_context or {},
            status="PENDING",
            expires_at=expires_at,
        )
        db.add(review)
        db.commit()
        db.refresh(review)
        logger.info("Created ReviewRequest %s for employee %s (category: %s, org: %s)", review.id, employee_id, category, final_org_id)
        return review

    @staticmethod
    def get_review_request(db: Session, review_id: str, organization_id: Optional[str] = None) -> Optional[ReviewRequest]:
        """Gets a review request by ID, automatically checking for expiration."""
        query = db.query(ReviewRequest).filter(ReviewRequest.id == review_id)
        if organization_id:
            query = query.filter(ReviewRequest.organization_id == organization_id)
        review = query.first()
        if review and review.status == "PENDING" and review.expires_at:
            exp = review.expires_at.replace(tzinfo=timezone.utc) if review.expires_at.tzinfo is None else review.expires_at
            if datetime.now(timezone.utc) > exp:
                review.status = "EXPIRED"
                review.resolved_at = datetime.now(timezone.utc)
                db.commit()
        return review

    @staticmethod
    def list_review_requests(
        db: Session,
        employee_id: Optional[str] = None,
        status: Optional[str] = None,
        organization_id: Optional[str] = None,
    ) -> List[ReviewRequest]:
        """Lists review requests with optional filters."""
        query = db.query(ReviewRequest)
        if organization_id:
            query = query.filter(ReviewRequest.organization_id == organization_id)
        if employee_id:
            query = query.filter(ReviewRequest.employee_id == employee_id)
        if status:
            query = query.filter(ReviewRequest.status == status)
        return query.order_by(ReviewRequest.created_at.desc()).all()

    @staticmethod
    def approve_review(
        db: Session,
        review_id: str,
        reason: Optional[str] = None,
        reviewer: str = "administrator",
    ) -> ReviewRequest:
        """Approves a pending review request."""
        review = GuardrailService.get_review_request(db, review_id)
        if not review:
            raise ValueError(f"ReviewRequest '{review_id}' not found.")
        if review.status != "PENDING":
            raise ValueError(f"Cannot approve review in status '{review.status}'.")

        review.status = "APPROVED"
        review.decision_reason = reason
        review.resolved_at = datetime.now(timezone.utc)
        review.resolved_by = reviewer
        db.commit()
        db.refresh(review)
        logger.info("ReviewRequest %s approved by %s.", review_id, reviewer)
        return review

    @staticmethod
    def reject_review(
        db: Session,
        review_id: str,
        reason: Optional[str] = None,
        reviewer: str = "administrator",
    ) -> ReviewRequest:
        """Rejects a pending review request."""
        review = GuardrailService.get_review_request(db, review_id)
        if not review:
            raise ValueError(f"ReviewRequest '{review_id}' not found.")
        if review.status != "PENDING":
            raise ValueError(f"Cannot reject review in status '{review.status}'.")

        review.status = "REJECTED"
        review.decision_reason = reason
        review.resolved_at = datetime.now(timezone.utc)
        review.resolved_by = reviewer
        db.commit()
        db.refresh(review)
        logger.info("ReviewRequest %s rejected by %s.", review_id, reviewer)
        return review

    # ──────────────────────────────────────────────────────────
    # Metrics & Observability Summary
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def get_guardrail_metrics_summary(db: Session) -> Dict[str, Any]:
        """Aggregates safety guardrail evaluation metrics."""
        total_evals = db.query(func.count(GuardrailEvent.id)).scalar() or 0
        blocked_count = db.query(func.count(GuardrailEvent.id)).filter(GuardrailEvent.decision == "BLOCK").scalar() or 0
        warning_count = db.query(func.count(GuardrailEvent.id)).filter(GuardrailEvent.decision == "WARN").scalar() or 0
        review_count = db.query(func.count(GuardrailEvent.id)).filter(GuardrailEvent.decision == "REVIEW").scalar() or 0
        injection_count = db.query(func.count(GuardrailEvent.id)).filter(GuardrailEvent.category == "PROMPT_INJECTION").scalar() or 0
        secret_leak_count = db.query(func.count(GuardrailEvent.id)).filter(GuardrailEvent.category == "SECRET_LEAKAGE").scalar() or 0

        pending_reviews = db.query(func.count(ReviewRequest.id)).filter(ReviewRequest.status == "PENDING").scalar() or 0
        resolved_reviews = db.query(func.count(ReviewRequest.id)).filter(ReviewRequest.status.in_(["APPROVED", "REJECTED"])).scalar() or 0
        total_reviews = db.query(func.count(ReviewRequest.id)).scalar() or 0

        block_rate = round(blocked_count / total_evals, 4) if total_evals > 0 else 0.0
        warning_rate = round(warning_count / total_evals, 4) if total_evals > 0 else 0.0

        return {
            "total_evaluations": total_evals,
            "blocked_count": blocked_count,
            "warning_count": warning_count,
            "review_count": review_count,
            "block_rate": block_rate,
            "warning_rate": warning_rate,
            "prompt_injections_detected": injection_count,
            "secret_leakages_sanitized": secret_leak_count,
            "total_review_requests": total_reviews,
            "pending_reviews": pending_reviews,
            "resolved_reviews": resolved_reviews,
        }


guardrail_service = GuardrailService()
