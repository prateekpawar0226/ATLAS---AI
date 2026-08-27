"""Webhook Security & Idempotent Processing Engine for Commercial Billing."""

import json
from typing import Any, Dict, Optional, Tuple
from sqlalchemy.orm import Session

from app.billing.base import BasePaymentProvider, PaymentWebhookEvent
from app.core.logging import logger
from app.models.billing import SubscriptionEvent


class WebhookSecurityManager:
    """Enforces cryptographic signature validation, replay window bounds, and event deduplication."""

    def __init__(self, provider: BasePaymentProvider):
        self.provider = provider

    def verify_and_parse(
        self,
        db: Session,
        raw_body: bytes,
        signature_header: str,
        secret: Optional[str] = None,
    ) -> Tuple[bool, Optional[PaymentWebhookEvent], str]:
        """Validates signature and processes payload safely.

        Returns: (is_valid, parsed_event, error_message)
        """
        # 1. Signature Verification
        if not self.provider.verify_webhook_signature(raw_body, signature_header, secret=secret):
            logger.warning("Webhook signature verification failed for provider: %s", self.provider.provider_name)
            return False, None, "Invalid signature or expired timestamp"

        # 2. JSON Decoding
        try:
            payload_dict = json.loads(raw_body.decode("utf-8"))
        except Exception as e:
            logger.error("Failed to decode webhook JSON: %s", str(e))
            return False, None, "Malformed JSON payload"

        # 3. Normalized parsing
        event = self.provider.parse_webhook_event(payload_dict)

        # 4. Idempotency / Deduplication Check
        existing_event = db.query(SubscriptionEvent).filter(
            SubscriptionEvent.event_key == event.event_id
        ).first()

        if existing_event:
            logger.info("Webhook event %s already processed (idempotent skip)", event.event_id)
            return True, None, "Event already processed"

        return True, event, ""
