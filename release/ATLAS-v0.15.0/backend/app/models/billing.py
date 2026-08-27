"""Database models for Commercial Billing, Subscriptions, Invoices and Webhook Events."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from app.db.session import Base


class CustomerBillingProfile(Base):
    """Links an organization to an external payment provider customer record."""
    __tablename__ = "customer_billing_profiles"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    provider_customer_id = Column(String(100), nullable=True, index=True)
    billing_email = Column(String(255), nullable=True)
    billing_name = Column(String(255), nullable=True)
    currency = Column(String(3), nullable=False, default="USD")
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class Subscription(Base):
    """Commercial subscription lifecycle tracking plan, provider state, and renewal intervals."""
    __tablename__ = "subscriptions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    billing_profile_id = Column(
        String(36),
        ForeignKey("customer_billing_profiles.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    plan_code = Column(String(50), nullable=False, default="FREE", index=True)
    provider_subscription_id = Column(String(100), nullable=True, index=True)
    status = Column(
        String(30),
        nullable=False,
        default="ACTIVE",
        index=True,
    )  # TRIAL, ACTIVE, PAST_DUE, GRACE, CANCELLED, EXPIRED, SUSPENDED
    current_period_start = Column(DateTime(timezone=True), nullable=True)
    current_period_end = Column(DateTime(timezone=True), nullable=True)
    cancel_at_period_end = Column(Boolean, nullable=False, default=False)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class SubscriptionEvent(Base):
    """Immutable audit trail of subscription state changes and webhook events."""
    __tablename__ = "subscription_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    subscription_id = Column(String(36), nullable=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    event_key = Column(String(100), nullable=True, unique=True, index=True)
    payload = Column(JSON, nullable=False, default=dict)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class InvoiceReference(Base):
    """Read-only reference to an external invoice for audit and customer billing visibility."""
    __tablename__ = "invoice_references"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    provider_invoice_id = Column(String(100), nullable=False, index=True)
    amount_due = Column(Float, nullable=False, default=0.0)
    amount_paid = Column(Float, nullable=False, default=0.0)
    currency = Column(String(3), nullable=False, default="USD")
    status = Column(String(30), nullable=False, default="PAID")  # PAID, OPEN, VOID, UNCOLLECTIBLE
    invoice_pdf_url = Column(Text, nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
