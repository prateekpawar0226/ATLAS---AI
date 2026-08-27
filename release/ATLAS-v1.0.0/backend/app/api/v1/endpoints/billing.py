"""API Endpoints for Commercial Billing, Subscriptions, and Payment Webhooks."""

from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_org_context, get_current_user
from app.auth.context import OrganizationContext
from app.billing.service import billing_service
from app.db.session import get_db
from app.models.user import User

router = APIRouter(prefix="/billing", tags=["Billing & Subscriptions"])


class CheckoutRequest(BaseModel):
    plan_code: str
    success_url: Optional[str] = None
    cancel_url: Optional[str] = None


class PortalRequest(BaseModel):
    return_url: Optional[str] = None


@router.get("/status")
def get_billing_status() -> Dict[str, Any]:
    """Returns billing provider configuration status."""
    return billing_service.get_status()


@router.get("/subscription")
def get_subscription_overview(
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Returns commercial subscription details, billing profile, and recent invoices."""
    return billing_service.get_subscription_overview(db, org_context.organization_id)


@router.post("/checkout")
def create_checkout_session(
    payload: CheckoutRequest,
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Initializes a checkout session for plan upgrade or subscription creation."""
    if org_context.role not in ["OWNER", "ADMIN"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Organization Owners or Admins can initiate billing checkouts.",
        )

    session = billing_service.create_checkout_session(
        db=db,
        organization_id=org_context.organization_id,
        plan_code=payload.plan_code,
        user_email=current_user.email,
        success_url=payload.success_url,
        cancel_url=payload.cancel_url,
    )
    return {
        "session_id": session.session_id,
        "checkout_url": session.checkout_url,
        "plan_code": session.plan_code,
        "expires_at": session.expires_at.isoformat() if session.expires_at else None,
    }


@router.post("/portal")
def create_portal_session(
    payload: PortalRequest,
    db: Session = Depends(get_db),
    org_context: OrganizationContext = Depends(get_current_org_context),
    current_user: User = Depends(get_current_user),
) -> Dict[str, Any]:
    """Initializes a customer billing management portal session."""
    if org_context.role not in ["OWNER", "ADMIN"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only Organization Owners or Admins can access the billing portal.",
        )

    session = billing_service.create_portal_session(
        db=db,
        organization_id=org_context.organization_id,
        return_url=payload.return_url,
    )
    return {
        "session_id": session.session_id,
        "portal_url": session.portal_url,
    }


@router.post("/webhook")
async def handle_billing_webhook(
    request: Request,
    db: Session = Depends(get_db),
    stripe_signature: Optional[str] = Header(None, alias="Stripe-Signature"),
    x_webhook_signature: Optional[str] = Header(None, alias="X-Webhook-Signature"),
) -> Dict[str, Any]:
    """Secure webhook handler for incoming payment provider lifecycle events."""
    raw_body = await request.body()
    sig = stripe_signature or x_webhook_signature or ""

    if not sig:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing signature header",
        )

    result = billing_service.process_webhook(
        db=db,
        raw_body=raw_body,
        signature_header=sig,
    )

    if result.get("status") == "error":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get("message", "Webhook processing failed"),
        )

    return result
