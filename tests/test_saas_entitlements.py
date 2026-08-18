"""Unit tests for SaaS entitlements, capability resolution, and feature gating."""

import uuid
import pytest
from app.models.organization import Organization
from app.saas.service import SaaSService
from app.saas.exceptions import FeatureNotEntitledError, OrganizationSuspendedError


def test_starter_plan_entitlements(db_session):
    """Verify standard entitlements for the STARTER plan."""
    org = Organization(id=str(uuid.uuid4()), name="Entitlement Org", slug="entitlement-org")
    db_session.add(org)
    db_session.commit()

    entitlements_data = SaaSService.get_resolved_entitlements(db_session, org.id)
    ent = entitlements_data["entitlements"]

    assert ent["AI_EMPLOYEES"] == 5
    assert ent["USERS"] == 10
    assert ent["CONNECTORS"] is True
    assert ent["ADVANCED_ANALYTICS"] is True
    assert ent["SECURITY_ANALYTICS"] is False


def test_free_plan_feature_gating(db_session):
    """Verify that FREE plan blocks features like CONNECTORS or ADVANCED_ANALYTICS."""
    org = Organization(id=str(uuid.uuid4()), name="Free Tier Org", slug="free-tier-org")
    db_session.add(org)
    db_session.commit()

    SaaSService.assign_plan(db_session, org.id, "FREE")

    assert SaaSService.check_feature_entitled(db_session, org.id, "KNOWLEDGE_SEARCH") is True
    assert SaaSService.check_feature_entitled(db_session, org.id, "CONNECTORS") is False
    assert SaaSService.check_feature_entitled(db_session, org.id, "ADVANCED_ANALYTICS") is False

    with pytest.raises(FeatureNotEntitledError):
        SaaSService.require_feature(db_session, org.id, "CONNECTORS")


def test_custom_entitlement_overrides(db_session):
    """Verify organization-level entitlement overrides take precedence over base plan."""
    org = Organization(id=str(uuid.uuid4()), name="Override Ent Org", slug="override-ent-org")
    db_session.add(org)
    db_session.commit()

    SaaSService.assign_plan(db_session, org.id, "FREE")
    assert SaaSService.check_feature_entitled(db_session, org.id, "SECURITY_ANALYTICS") is False

    # Apply override granting SECURITY_ANALYTICS
    SaaSService.set_overrides(
        db=db_session,
        organization_id=org.id,
        entitlement_overrides={"SECURITY_ANALYTICS": True, "AI_EMPLOYEES": 25},
    )

    assert SaaSService.check_feature_entitled(db_session, org.id, "SECURITY_ANALYTICS") is True
    entitlements_data = SaaSService.get_resolved_entitlements(db_session, org.id)
    assert entitlements_data["entitlements"]["AI_EMPLOYEES"] == 25


def test_suspended_organization_feature_denial(db_session):
    """Verify suspended organizations cannot access active features."""
    org = Organization(id=str(uuid.uuid4()), name="Suspended Ent Org", slug="suspended-ent-org")
    db_session.add(org)
    db_session.commit()

    SaaSService.update_assignment_status(db_session, org.id, "SUSPENDED")

    assert SaaSService.check_feature_entitled(db_session, org.id, "CONNECTORS") is False
    with pytest.raises(OrganizationSuspendedError):
        SaaSService.require_feature(db_session, org.id, "CONNECTORS")
