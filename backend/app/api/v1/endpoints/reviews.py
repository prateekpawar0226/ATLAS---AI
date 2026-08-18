"""Human review request queue REST API endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.guardrail import (
    ReviewRequestResponse,
    ReviewRequestListResponse,
    ReviewDecisionRequest,
)
from app.services.guardrail_service import guardrail_service

router = APIRouter()


@router.get("/reviews", response_model=ReviewRequestListResponse)
def list_reviews(
    employee_id: Optional[str] = Query(None, description="Filter by employee ID"),
    status: Optional[str] = Query(None, description="Filter by status (PENDING, APPROVED, REJECTED, EXPIRED, CANCELLED)"),
    db: Session = Depends(get_db),
):
    """Lists human review queue requests."""
    reviews = guardrail_service.list_review_requests(
        db=db,
        employee_id=employee_id,
        status=status,
    )
    return ReviewRequestListResponse(
        reviews=[ReviewRequestResponse.model_validate(r) for r in reviews],
        total=len(reviews),
    )


@router.get("/reviews/{review_id}", response_model=ReviewRequestResponse)
def get_review(review_id: str, db: Session = Depends(get_db)):
    """Retrieves a single review request by ID."""
    review = guardrail_service.get_review_request(db, review_id)
    if not review:
        raise HTTPException(status_code=404, detail=f"ReviewRequest '{review_id}' not found.")
    return ReviewRequestResponse.model_validate(review)


@router.post("/reviews/{review_id}/approve", response_model=ReviewRequestResponse)
def approve_review_endpoint(
    review_id: str,
    payload: ReviewDecisionRequest = None,
    db: Session = Depends(get_db),
):
    """Approves a pending review request."""
    try:
        reason = payload.reason if payload else None
        reviewer = payload.reviewer if payload and payload.reviewer else "administrator"
        review = guardrail_service.approve_review(db, review_id, reason=reason, reviewer=reviewer)
        return ReviewRequestResponse.model_validate(review)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/reviews/{review_id}/reject", response_model=ReviewRequestResponse)
def reject_review_endpoint(
    review_id: str,
    payload: ReviewDecisionRequest = None,
    db: Session = Depends(get_db),
):
    """Rejects a pending review request."""
    try:
        reason = payload.reason if payload else None
        reviewer = payload.reviewer if payload and payload.reviewer else "administrator"
        review = guardrail_service.reject_review(db, review_id, reason=reason, reviewer=reviewer)
        return ReviewRequestResponse.model_validate(review)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
