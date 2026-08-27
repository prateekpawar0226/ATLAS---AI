"""Tests for Commercial Billing Architecture, Subscriptions & Provider Decoupling."""

import pytest
import uuid
from app.db.session import SessionLocal, engine, Base
from app.models.organization import Organization
from app.models.billing import CustomerBillingProfile, Subscription, SubscriptionEvent
from app.models.saas import Plan, PlanVersion, OrganizationPlanAssignment
from app.billing.service import BillingService
from app.billing.providers.mock_provider import MockPaymentProvider
from app.billing.base import SubscriptionStatus


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def test_org(db_session):
    org = Organization(
        id=str(uuid.uuid4()),
        name="Billing Test Org",
        slug=f"billing-org-{uuid.uuid4().hex[:6]}",
        status="ACTIVE",
    )
    db_session.add(org)
    db_session.commit()
    return org


def test_billing_service_status():
    """Validates billing service reports operational provider status."""
    service = BillingService(MockPaymentProvider())
    status_info = service.get_status()
    assert status_info["provider"] == "mock"
    assert status_info["is_configured"] is True
    assert "USD" in status_info["supported_currencies"]


def test_checkout_and_portal_sessions(db_session, test_org):
    """Validates creation of checkout and portal sessions."""
    service = BillingService(MockPaymentProvider())
    
    # 1. Create Checkout Session
    checkout = service.create_checkout_session(
        db=db_session,
        organization_id=test_org.id,
        plan_code="PRO",
        user_email="admin@billing.example",
    )
    assert checkout.session_id.startswith("mock_cs_")
    assert checkout.plan_code == "PRO"
    assert checkout.organization_id == test_org.id

    # 2. Verify Profile Initialized
    profile = db_session.query(CustomerBillingProfile).filter(
        CustomerBillingProfile.organization_id == test_org.id
    ).first()
    assert profile is not None
    assert profile.billing_email == "admin@billing.example"

    # 3. Create Portal Session
    portal = service.create_portal_session(
        db=db_session,
        organization_id=test_org.id,
    )
    assert portal.session_id.startswith("mock_pts_")
    assert portal.organization_id == test_org.id


def test_subscription_overview(db_session, test_org):
    """Validates retrieval of complete subscription overview."""
    service = BillingService(MockPaymentProvider())
    overview = service.get_subscription_overview(db_session, test_org.id)

    assert overview["organization_id"] == test_org.id
    assert overview["plan_code"] == "FREE"
    assert "billing_profile" in overview
    assert "provider_status" in overview
