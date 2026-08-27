"""Commercial Billing & Subscription Service.
Orchestrates payment provider operations, subscription lifecycle, and plan synchronizations.
"""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.billing.base import (
    BasePaymentProvider,
    PaymentCheckoutSession,
    CustomerPortalSession,
    PaymentEventType,
    PaymentWebhookEvent,
    SubscriptionStatus,
)
from app.billing.providers.mock_provider import MockPaymentProvider
from app.billing.providers.stripe_provider import StripePaymentProvider
from app.billing.webhook import WebhookSecurityManager
from app.core.config import settings
from app.core.logging import logger
from app.models.billing import (
    CustomerBillingProfile,
    InvoiceReference,
    Subscription,
    SubscriptionEvent,
)
from app.models.saas import (
    OrganizationPlanAssignment,
    Plan,
    PlanVersion,
    SaaSAuditEvent,
)


class BillingService:
    """Central business logic for billing operations, subscriptions, and provider decoupling."""

    def __init__(self, provider: Optional[BasePaymentProvider] = None):
        if provider:
            self.provider = provider
        elif getattr(settings, "PAYMENT_PROVIDER", "mock").lower() == "stripe":
            self.provider = StripePaymentProvider()
        else:
            self.provider = MockPaymentProvider()

        self.webhook_manager = WebhookSecurityManager(self.provider)

    def get_status(self) -> Dict[str, Any]:
        """Returns current payment gateway operational status and mode."""
        return {
            "provider": self.provider.provider_name,
            "is_configured": self.provider.is_configured,
            "mode": "live" if self.provider.is_configured and self.provider.provider_name != "mock" else "development_simulated",
            "supported_currencies": ["USD", "EUR", "GBP"],
        }

    def get_or_create_billing_profile(
        self,
        db: Session,
        organization_id: str,
        billing_email: Optional[str] = None,
        billing_name: Optional[str] = None,
    ) -> CustomerBillingProfile:
        """Retrieves or initializes a billing profile for an organization."""
        profile = db.query(CustomerBillingProfile).filter(
            CustomerBillingProfile.organization_id == organization_id
        ).first()

        if not profile:
            profile = CustomerBillingProfile(
                id=str(uuid.uuid4()),
                organization_id=organization_id,
                billing_email=billing_email,
                billing_name=billing_name,
                currency="USD",
            )
            db.add(profile)
            db.flush()

        return profile

    def get_subscription_overview(
        self,
        db: Session,
        organization_id: str,
    ) -> Dict[str, Any]:
        """Returns complete commercial subscription, billing profile, and invoice summary."""
        profile = db.query(CustomerBillingProfile).filter(
            CustomerBillingProfile.organization_id == organization_id
        ).first()

        subscription = db.query(Subscription).filter(
            Subscription.organization_id == organization_id
        ).first()

        invoices = db.query(InvoiceReference).filter(
            InvoiceReference.organization_id == organization_id
        ).order_by(InvoiceReference.created_at.desc()).limit(10).all()

        plan_assignment = db.query(OrganizationPlanAssignment).filter(
            OrganizationPlanAssignment.organization_id == organization_id
        ).first()

        current_plan_code = subscription.plan_code if subscription else (
            plan_assignment.plan.code if plan_assignment and plan_assignment.plan else "FREE"
        )
        status = subscription.status if subscription else (
            plan_assignment.status if plan_assignment else "ACTIVE"
        )

        return {
            "organization_id": organization_id,
            "plan_code": current_plan_code,
            "status": status,
            "billing_profile": {
                "id": profile.id if profile else None,
                "billing_email": profile.billing_email if profile else None,
                "billing_name": profile.billing_name if profile else None,
                "currency": profile.currency if profile else "USD",
            },
            "subscription": {
                "id": subscription.id if subscription else None,
                "provider_subscription_id": subscription.provider_subscription_id if subscription else None,
                "status": status,
                "current_period_start": subscription.current_period_start.isoformat() if subscription and subscription.current_period_start else None,
                "current_period_end": subscription.current_period_end.isoformat() if subscription and subscription.current_period_end else None,
                "cancel_at_period_end": subscription.cancel_at_period_end if subscription else False,
            } if subscription else None,
            "invoices": [
                {
                    "id": inv.id,
                    "provider_invoice_id": inv.provider_invoice_id,
                    "amount_due": inv.amount_due,
                    "amount_paid": inv.amount_paid,
                    "currency": inv.currency,
                    "status": inv.status,
                    "invoice_pdf_url": inv.invoice_pdf_url,
                    "created_at": inv.created_at.isoformat(),
                }
                for inv in invoices
            ],
            "provider_status": self.get_status(),
        }

    def create_checkout_session(
        self,
        db: Session,
        organization_id: str,
        plan_code: str,
        user_email: Optional[str] = None,
        success_url: Optional[str] = None,
        cancel_url: Optional[str] = None,
    ) -> PaymentCheckoutSession:
        """Initializes a checkout flow."""
        self.get_or_create_billing_profile(db, organization_id, billing_email=user_email)
        return self.provider.create_checkout_session(
            organization_id=organization_id,
            plan_code=plan_code,
            customer_email=user_email,
            success_url=success_url,
            cancel_url=cancel_url,
        )

    def create_portal_session(
        self,
        db: Session,
        organization_id: str,
        return_url: Optional[str] = None,
    ) -> CustomerPortalSession:
        """Initializes a customer management portal flow."""
        profile = self.get_or_create_billing_profile(db, organization_id)
        cust_id = profile.provider_customer_id or f"cus_{organization_id[:8]}"
        return self.provider.create_portal_session(
            organization_id=organization_id,
            provider_customer_id=cust_id,
            return_url=return_url,
        )

    def process_webhook(
        self,
        db: Session,
        raw_body: bytes,
        signature_header: str,
        secret: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Verifies signature, processes webhook event, and updates subscription state."""
        is_valid, event, msg = self.webhook_manager.verify_and_parse(
            db=db,
            raw_body=raw_body,
            signature_header=signature_header,
            secret=secret,
        )

        if not is_valid:
            return {"status": "error", "message": msg}

        if event is None:
            # Deduplicated skip
            return {"status": "skipped", "message": msg}

        # Handle specific event types
        if not event.organization_id:
            logger.warning("Webhook event %s lacks organization_id metadata", event.event_id)
            return {"status": "skipped", "message": "Missing organization_id metadata"}

        profile = self.get_or_create_billing_profile(db, event.organization_id)
        if event.provider_customer_id:
            profile.provider_customer_id = event.provider_customer_id

        # Update or create subscription
        subscription = db.query(Subscription).filter(
            Subscription.organization_id == event.organization_id
        ).first()

        if not subscription:
            subscription = Subscription(
                id=str(uuid.uuid4()),
                organization_id=event.organization_id,
                billing_profile_id=profile.id,
                plan_code=event.plan_code or "FREE",
                provider_subscription_id=event.provider_subscription_id,
                status=SubscriptionStatus.ACTIVE.value,
            )
            db.add(subscription)
        else:
            if event.plan_code:
                subscription.plan_code = event.plan_code
            if event.provider_subscription_id:
                subscription.provider_subscription_id = event.provider_subscription_id

        # State transition mapping
        if event.event_type == PaymentEventType.CHECKOUT_COMPLETED or event.event_type == PaymentEventType.SUBSCRIPTION_CREATED:
            subscription.status = SubscriptionStatus.ACTIVE.value
        elif event.event_type == PaymentEventType.SUBSCRIPTION_DELETED:
            subscription.status = SubscriptionStatus.CANCELLED.value
        elif event.event_type == PaymentEventType.INVOICE_FAILED:
            subscription.status = SubscriptionStatus.PAST_DUE.value

        # Record immutable audit event
        sub_event = SubscriptionEvent(
            id=str(uuid.uuid4()),
            organization_id=event.organization_id,
            subscription_id=subscription.id,
            event_type=event.event_type.value,
            event_key=event.event_id,
            payload=event.raw_payload,
        )
        db.add(sub_event)

        # Synchronize Plan Assignment in SaaS Control Plane
        if event.plan_code:
            plan_record = db.query(Plan).filter(Plan.code == event.plan_code).first()
            if plan_record:
                latest_version = db.query(PlanVersion).filter(
                    PlanVersion.plan_id == plan_record.id,
                    PlanVersion.is_active == True,
                ).order_by(PlanVersion.version.desc()).first()

                assignment = db.query(OrganizationPlanAssignment).filter(
                    OrganizationPlanAssignment.organization_id == event.organization_id
                ).first()

                if assignment:
                    assignment.plan_id = plan_record.id
                    assignment.plan_version_id = latest_version.id if latest_version else None
                    assignment.status = subscription.status
                else:
                    assignment = OrganizationPlanAssignment(
                        id=str(uuid.uuid4()),
                        organization_id=event.organization_id,
                        plan_id=plan_record.id,
                        plan_version_id=latest_version.id if latest_version else None,
                        status=subscription.status,
                    )
                    db.add(assignment)

                saas_audit = SaaSAuditEvent(
                    id=str(uuid.uuid4()),
                    organization_id=event.organization_id,
                    event_type="PLAN_ASSIGNED",
                    action="WEBHOOK_SYNC",
                    details={
                        "plan_code": event.plan_code,
                        "subscription_status": subscription.status,
                        "event_id": event.event_id,
                    },
                )
                db.add(saas_audit)

        db.commit()
        return {"status": "success", "event_id": event.event_id, "plan_code": event.plan_code}


billing_service = BillingService()
