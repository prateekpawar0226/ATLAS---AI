"""In-product support and customer feedback endpoints."""

import re
from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.auth.dependencies import (
    get_current_user,
    get_current_org_context,
)
from app.auth.context import OrganizationContext
from app.models.user import User
from app.models.feedback import SupportTicket, ProductFeedback

router = APIRouter()

# Secret detection heuristic pattern to warn/sanitize
SECRET_PATTERN = re.compile(r"(sk-[a-zA-Z0-9]{20,}|AKIA[0-9A-Z]{16}|bearer\s+[a-zA-Z0-9_\-\.]{20,}|password\s*=\s*[^\s]+)", re.IGNORECASE)


class SupportTicketCreate(BaseModel):
    category: str = Field("GENERAL", description="TECHNICAL, BILLING_QUESTION, AI_BEHAVIOR, GENERAL")
    subject: str = Field(..., min_length=3, max_length=200)
    message: str = Field(..., min_length=10, max_length=5000)
    priority: str = Field("MEDIUM", description="LOW, MEDIUM, HIGH, URGENT")


class ProductFeedbackCreate(BaseModel):
    category: str = Field("USABILITY", description="BUG, FEATURE_REQUEST, USABILITY, OTHER")
    rating: Optional[int] = Field(None, ge=1, le=5)
    comment: str = Field(..., min_length=5, max_length=3000)
    page_url: Optional[str] = None


@router.get("/tickets", response_model=Dict[str, Any])
def list_support_tickets(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """List support tickets for the current tenant."""
    tickets = (
        db.query(SupportTicket)
        .filter(SupportTicket.organization_id == org_ctx.organization_id)
        .order_by(SupportTicket.created_at.desc())
        .all()
    )
    return {"tickets": [t.to_dict() for t in tickets]}


@router.post("/tickets", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def create_support_ticket(
    payload: SupportTicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Create an in-product support ticket with secret scrubbing."""
    sanitized_message = SECRET_PATTERN.sub("[REDACTED_SECRET]", payload.message)
    sanitized_subject = SECRET_PATTERN.sub("[REDACTED_SECRET]", payload.subject)

    ticket = SupportTicket(
        organization_id=org_ctx.organization_id,
        user_id=current_user.id,
        category=payload.category,
        subject=sanitized_subject,
        message=sanitized_message,
        priority=payload.priority,
        status="OPEN",
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket.to_dict()


@router.post("/feedback", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def submit_product_feedback(
    payload: ProductFeedbackCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Submit product feedback or feature request with secret scrubbing."""
    sanitized_comment = SECRET_PATTERN.sub("[REDACTED_SECRET]", payload.comment)

    feedback = ProductFeedback(
        organization_id=org_ctx.organization_id,
        user_id=current_user.id,
        category=payload.category,
        rating=payload.rating,
        comment=sanitized_comment,
        page_url=payload.page_url,
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return {
        "id": feedback.id,
        "message": "Thank you for your feedback! It helps improve ATLAS.",
        "feedback": feedback.to_dict(),
    }
