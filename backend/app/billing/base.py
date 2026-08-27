"""Base abstraction and data structures for Commercial Payment Providers."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional


class SubscriptionStatus(str, Enum):
    """Commercial subscription lifecycle states."""
    TRIAL = "TRIAL"
    ACTIVE = "ACTIVE"
    PAST_DUE = "PAST_DUE"
    GRACE = "GRACE"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
    SUSPENDED = "SUSPENDED"


class PaymentEventType(str, Enum):
    """Normalized webhook event categories."""
    CHECKOUT_COMPLETED = "checkout.session.completed"
    SUBSCRIPTION_CREATED = "customer.subscription.created"
    SUBSCRIPTION_UPDATED = "customer.subscription.updated"
    SUBSCRIPTION_DELETED = "customer.subscription.deleted"
    INVOICE_PAID = "invoice.payment_succeeded"
    INVOICE_FAILED = "invoice.payment_failed"
    UNKNOWN = "unknown"


@dataclass
class PaymentCheckoutSession:
    """Represents an initialized checkout session for customer redirection."""
    session_id: str
    checkout_url: str
    organization_id: str
    plan_code: str
    expires_at: Optional[datetime] = None


@dataclass
class CustomerPortalSession:
    """Represents an initialized self-serve customer management portal session."""
    session_id: str
    portal_url: str
    organization_id: str


@dataclass
class SubscriptionInfo:
    """Normalized representation of an external subscription record."""
    provider_subscription_id: str
    provider_customer_id: str
    plan_code: str
    status: SubscriptionStatus
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
    cancel_at_period_end: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PaymentWebhookEvent:
    """Structured, verified webhook event payload."""
    event_id: str
    event_type: PaymentEventType
    organization_id: Optional[str]
    provider_customer_id: Optional[str]
    provider_subscription_id: Optional[str]
    plan_code: Optional[str]
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    raw_payload: Dict[str, Any] = field(default_factory=dict)


class BasePaymentProvider(ABC):
    """Abstract Payment Provider interface decouples ATLAS from specific billing vendors."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Identifier for the payment provider (e.g., 'mock', 'stripe')."""
        pass

    @property
    @abstractmethod
    def is_configured(self) -> bool:
        """True if the provider has valid live credentials configured."""
        pass

    @abstractmethod
    def create_checkout_session(
        self,
        organization_id: str,
        plan_code: str,
        customer_email: Optional[str] = None,
        success_url: Optional[str] = None,
        cancel_url: Optional[str] = None,
    ) -> PaymentCheckoutSession:
        """Generates a checkout URL for customer subscription creation/upgrade."""
        pass

    @abstractmethod
    def create_portal_session(
        self,
        organization_id: str,
        provider_customer_id: str,
        return_url: Optional[str] = None,
    ) -> CustomerPortalSession:
        """Generates a customer self-serve billing portal URL."""
        pass

    @abstractmethod
    def verify_webhook_signature(
        self,
        payload_bytes: bytes,
        signature_header: str,
        secret: Optional[str] = None,
    ) -> bool:
        """Cryptographically verifies incoming webhook payload authenticity."""
        pass

    @abstractmethod
    def parse_webhook_event(self, payload_dict: Dict[str, Any]) -> PaymentWebhookEvent:
        """Normalizes vendor-specific webhook payload into PaymentWebhookEvent."""
        pass

    @abstractmethod
    def get_subscription(self, provider_subscription_id: str) -> Optional[SubscriptionInfo]:
        """Fetches normalized subscription information from the provider."""
        pass
