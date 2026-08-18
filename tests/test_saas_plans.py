"""Unit tests for SaaS plans, versions, seeding, and plan assignments."""

import uuid
import pytest
from app.models.organization import Organization
from app.models.saas import Plan, PlanVersion, OrganizationPlanAssignment
from app.saas.plans import seed_default_plans, DEFAULT_PLANS
from app.saas.service import SaaSService
from app.saas.exceptions import PlanNotFoundError


def test_seed_default_plans(db_session):
    """Verify that all default plan tiers and version 1 are seeded correctly."""
    plans = seed_default_plans(db_session)
    assert len(plans) == 5

    codes = [p.code for p in plans]
    for expected in ["FREE", "STARTER", "PROFESSIONAL", "BUSINESS", "ENTERPRISE"]:
        assert expected in codes

    # Idempotent re-seed
    plans_reseed = seed_default_plans(db_session)
    assert len(plans_reseed) == 5


def test_organization_default_plan_assignment(db_session):
    """Verify that any organization receives the STARTER plan by default."""
    org = Organization(id=str(uuid.uuid4()), name="SaaS Test Org", slug="saas-test-org")
    db_session.add(org)
    db_session.commit()

    assignment = SaaSService.get_organization_assignment(db_session, org.id)
    assert assignment is not None
    assert assignment.organization_id == org.id
    assert assignment.status == "ACTIVE"
    assert assignment.plan is not None
    assert assignment.plan.code == "STARTER"
    assert assignment.plan_version is not None
    assert assignment.plan_version.version == 1


def test_plan_change_lifecycle(db_session):
    """Verify switching plans updates the assignment and logs an audit event."""
    org = Organization(id=str(uuid.uuid4()), name="Plan Upgrade Org", slug="plan-upgrade-org")
    db_session.add(org)
    db_session.commit()

    assignment = SaaSService.assign_plan(
        db=db_session,
        organization_id=org.id,
        plan_code="PROFESSIONAL",
        status="ACTIVE",
    )
    assert assignment.plan.code == "PROFESSIONAL"
    assert assignment.status == "ACTIVE"

    # Verify audit event was logged
    audit_events = SaaSService.get_organization_assignment(db_session, org.id)
    from app.saas.repository import SaaSRepository
    events = SaaSRepository.list_audit_events(db_session, org.id)
    assert len(events) >= 1
    assert any(e.event_type == "PLAN_ASSIGNED" for e in events)


def test_invalid_plan_assignment_raises_error(db_session):
    """Verify assigning a non-existent plan code raises PlanNotFoundError."""
    org = Organization(id=str(uuid.uuid4()), name="Invalid Plan Org", slug="invalid-plan-org")
    db_session.add(org)
    db_session.commit()

    with pytest.raises(PlanNotFoundError):
        SaaSService.assign_plan(
            db=db_session,
            organization_id=org.id,
            plan_code="NON_EXISTENT_TIER",
        )
