"""Tests for Webhook Cryptographic Verification, Replay Defense, and Idempotency."""

import json
import time
import uuid
import pytest
from app.db.session import SessionLocal, engine, Base
from app.models.organization import Organization
from app.models.billing import Subscription, SubscriptionEvent
from app.models.saas import Plan, PlanVersion, OrganizationPlanAssignment
from app.billing.service import BillingService
from app.billing.providers.mock_provider import MockPaymentProvider
from app.billing.base import PaymentEventType, SubscriptionStatus


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def billing_setup(db_session):
    org = Organization(
        id=str(uuid.uuid4()),
        name="Webhook Test Org",
        slug=f"wh-org-{uuid.uuid4().hex[:6]}",
        status="ACTIVE",
    )
    db_session.add(org)

    plan = db_session.query(Plan).filter(Plan.code == "PRO").first()
    if not plan:
        plan = Plan(
            id=str(uuid.uuid4()),
            code="PRO",
            name="Pro Plan",
            status="ACTIVE",
        )
        db_session.add(plan)
        db_session.flush()

        plan_ver = PlanVersion(
            id=str(uuid.uuid4()),
            plan_id=plan.id,
            version=1,
            entitlements={"TEAM_MEMBERS": 20},
            quotas={"MONTHLY_TOKENS": 500000},
            is_active=True,
        )
        db_session.add(plan_ver)

    db_session.commit()
    return org, plan


def test_webhook_signature_verification_success(db_session, billing_setup):
    """Validates successful signature verification and subscription state transition."""
    org, plan = billing_setup
    provider = MockPaymentProvider(webhook_secret="test_secret_wh_123")
    service = BillingService(provider)

    event_id = f"evt_{uuid.uuid4().hex[:12]}"
    payload = {
        "id": event_id,
        "type": "checkout.session.completed",
        "data": {
            "object": {
                "id": f"cs_{uuid.uuid4().hex[:8]}",
                "customer": f"cus_{uuid.uuid4().hex[:8]}",
                "subscription": f"sub_{uuid.uuid4().hex[:8]}",
                "metadata": {
                    "organization_id": org.id,
                    "plan_code": "PRO",
                },
            }
        }
    }
    raw_body = json.dumps(payload).encode("utf-8")
    sig_header = provider.compute_signature(raw_body, secret="test_secret_wh_123")

    # Process Webhook
    result = service.process_webhook(
        db=db_session,
        raw_body=raw_body,
        signature_header=sig_header,
        secret="test_secret_wh_123",
    )

    assert result["status"] == "success"
    assert result["event_id"] == event_id
    assert result["plan_code"] == "PRO"

    # Verify subscription state
    sub = db_session.query(Subscription).filter(Subscription.organization_id == org.id).first()
    assert sub is not None
    assert sub.status == SubscriptionStatus.ACTIVE.value
    assert sub.plan_code == "PRO"

    # Verify SaaS Plan Assignment synced
    assignment = db_session.query(OrganizationPlanAssignment).filter(
        OrganizationPlanAssignment.organization_id == org.id
    ).first()
    assert assignment is not None
    assert assignment.plan_id == plan.id


def test_webhook_replay_attack_rejected(db_session, billing_setup):
    """Validates that expired webhook signatures outside tolerance window are rejected."""
    org, _ = billing_setup
    provider = MockPaymentProvider(webhook_secret="test_secret_wh_123")
    service = BillingService(provider)

    payload = {"id": "evt_old_1", "type": "checkout.session.completed"}
    raw_body = json.dumps(payload).encode("utf-8")
    
    # 400 seconds in the past (exceeds 300s window)
    old_ts = int(time.time()) - 400
    sig_header = provider.compute_signature(raw_body, secret="test_secret_wh_123", timestamp=old_ts)

    result = service.process_webhook(
        db=db_session,
        raw_body=raw_body,
        signature_header=sig_header,
        secret="test_secret_wh_123",
    )
    assert result["status"] == "error"


def test_webhook_idempotent_deduplication(db_session, billing_setup):
    """Validates that duplicate event IDs are skipped gracefully without double-processing."""
    org, _ = billing_setup
    provider = MockPaymentProvider(webhook_secret="test_secret_wh_123")
    service = BillingService(provider)

    event_id = f"evt_dup_{uuid.uuid4().hex[:8]}"
    payload = {
        "id": event_id,
        "type": "customer.subscription.updated",
        "data": {
            "object": {
                "id": "sub_123",
                "metadata": {"organization_id": org.id, "plan_code": "PRO"}
            }
        }
    }
    raw_body = json.dumps(payload).encode("utf-8")
    sig_header = provider.compute_signature(raw_body, secret="test_secret_wh_123")

    # 1. First execution
    res1 = service.process_webhook(db=db_session, raw_body=raw_body, signature_header=sig_header, secret="test_secret_wh_123")
    assert res1["status"] == "success"

    # 2. Second execution (duplicate event_id)
    res2 = service.process_webhook(db=db_session, raw_body=raw_body, signature_header=sig_header, secret="test_secret_wh_123")
    assert res2["status"] == "skipped"
