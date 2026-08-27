"""Zero-Cost Mock Payment Provider for local development, CI tests, and offline execution."""

import hashlib
import hmac
import time
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, Optional

from app.billing.base import (
    BasePaymentProvider,
    CustomerPortalSession,
    PaymentCheckoutSession,
    PaymentEventType,
    PaymentWebhookEvent,
    SubscriptionInfo,
    SubscriptionStatus,
)


class MockPaymentProvider(BasePaymentProvider):
    """Deterministic, zero-cost mock payment provider."""

    def __init__(self, webhook_secret: str = "mock_whsec_test_secret_key_123"):
        self.webhook_secret = webhook_secret
        self._subscriptions: Dict[str, SubscriptionInfo] = {}

    @property
    def provider_name(self) -> str:
        return "mock"

    @property
    def is_configured(self) -> bool:
        return True

    def create_checkout_session(
        self,
        organization_id: str,
        plan_code: str,
        customer_email: Optional[str] = None,
        success_url: Optional[str] = None,
        cancel_url: Optional[str] = None,
    ) -> PaymentCheckoutSession:
        session_id = f"mock_cs_{uuid.uuid4().hex[:16]}"
        checkout_url = success_url or f"https://billing.local.atlas/mock/checkout/{session_id}"
        expires_at = datetime.now(timezone.utc) + timedelta(hours=24)

        # Pre-seed a subscription record in memory for retrieval testing
        sub_id = f"mock_sub_{uuid.uuid4().hex[:16]}"
        cust_id = f"mock_cus_{uuid.uuid4().hex[:16]}"
        self._subscriptions[sub_id] = SubscriptionInfo(
            provider_subscription_id=sub_id,
            provider_customer_id=cust_id,
            plan_code=plan_code,
            status=SubscriptionStatus.ACTIVE,
            current_period_start=datetime.now(timezone.utc),
            current_period_end=datetime.now(timezone.utc) + timedelta(days=30),
            cancel_at_period_end=False,
            metadata={"organization_id": organization_id},
        )

        return PaymentCheckoutSession(
            session_id=session_id,
            checkout_url=checkout_url,
            organization_id=organization_id,
            plan_code=plan_code,
            expires_at=expires_at,
        )

    def create_portal_session(
        self,
        organization_id: str,
        provider_customer_id: str,
        return_url: Optional[str] = None,
    ) -> CustomerPortalSession:
        session_id = f"mock_pts_{uuid.uuid4().hex[:16]}"
        portal_url = return_url or f"https://billing.local.atlas/mock/portal/{session_id}"
        return CustomerPortalSession(
            session_id=session_id,
            portal_url=portal_url,
            organization_id=organization_id,
        )

    def compute_signature(self, payload_bytes: bytes, secret: Optional[str] = None, timestamp: Optional[int] = None) -> str:
        """Helper to generate valid test signatures for mock webhook events."""
        sec = secret or self.webhook_secret
        ts = timestamp or int(time.time())
        signed_payload = f"t={ts}.".encode("utf-8") + payload_bytes
        computed = hmac.new(sec.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
        return f"t={ts},v1={computed}"

    def verify_webhook_signature(
        self,
        payload_bytes: bytes,
        signature_header: str,
        secret: Optional[str] = None,
    ) -> bool:
        if not signature_header or not payload_bytes:
            return False

        sec = secret or self.webhook_secret
        try:
            elements = dict(item.split("=", 1) for item in signature_header.split(","))
            ts_str = elements.get("t")
            v1_sig = elements.get("v1")
            if not ts_str or not v1_sig:
                return False

            # Check timestamp freshness (replay attack prevention, 300s window)
            event_ts = int(ts_str)
            now = int(time.time())
            if abs(now - event_ts) > 300:
                return False

            signed_payload = f"t={ts_str}.".encode("utf-8") + payload_bytes
            expected_sig = hmac.new(sec.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()
            return hmac.compare_digest(expected_sig, v1_sig)
        except Exception:
            return False

    def parse_webhook_event(self, payload_dict: Dict[str, Any]) -> PaymentWebhookEvent:
        event_id = payload_dict.get("id", str(uuid.uuid4()))
        event_type_str = payload_dict.get("type", "unknown")

        try:
            event_type = PaymentEventType(event_type_str)
        except ValueError:
            event_type = PaymentEventType.UNKNOWN

        data_obj = payload_dict.get("data", {}).get("object", {})
        metadata = data_obj.get("metadata", {})
        org_id = metadata.get("organization_id") or data_obj.get("organization_id")
        cust_id = data_obj.get("customer")
        sub_id = data_obj.get("subscription") or data_obj.get("id")
        plan_code = metadata.get("plan_code") or data_obj.get("plan_code")

        return PaymentWebhookEvent(
            event_id=event_id,
            event_type=event_type,
            organization_id=org_id,
            provider_customer_id=cust_id,
            provider_subscription_id=sub_id,
            plan_code=plan_code,
            raw_payload=payload_dict,
        )

    def get_subscription(self, provider_subscription_id: str) -> Optional[SubscriptionInfo]:
        return self._subscriptions.get(provider_subscription_id)
