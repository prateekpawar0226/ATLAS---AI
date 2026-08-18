"""Security tests verifying strict multi-tenant isolation and IDOR defense in SaaS Control Plane."""

import uuid
import pytest
from app.models.organization import Organization
from app.saas.service import SaaSService


def test_saas_multi_tenant_quota_isolation(db_session):
    """Verify that Tenant A consuming quota does not alter or deplete Tenant B's quota."""
    org_a = Organization(id=str(uuid.uuid4()), name="Tenant A SaaS", slug="tenant-a-saas")
    org_b = Organization(id=str(uuid.uuid4()), name="Tenant B SaaS", slug="tenant-b-saas")
    db_session.add_all([org_a, org_b])
    db_session.commit()

    # Assign FREE plan to both (MAX_AI_EMPLOYEES is 2)
    SaaSService.assign_plan(db_session, org_a.id, "FREE")
    SaaSService.assign_plan(db_session, org_b.id, "FREE")

    # Tenant A creates 2 employees -> exhaust quota
    SaaSService.record_usage(
        db=db_session,
        organization_id=org_a.id,
        metric="MAX_AI_EMPLOYEES",
        quantity=2.0,
        period="LIFETIME",
        source="EMPLOYEE",
    )
    db_session.commit()

    # Check Tenant A status
    summary_a = SaaSService.get_quota_summary(db_session, org_a.id)
    emp_meter_a = next(m for m in summary_a["quota_meters"] if m["metric"] == "MAX_AI_EMPLOYEES")
    assert emp_meter_a["used"] == 2.0
    assert emp_meter_a["remaining"] == 0.0
    assert emp_meter_a["state"] == "BLOCKED"

    # Check Tenant B status -> Must be completely unaffected (used == 0, remaining == 2)
    summary_b = SaaSService.get_quota_summary(db_session, org_b.id)
    emp_meter_b = next(m for m in summary_b["quota_meters"] if m["metric"] == "MAX_AI_EMPLOYEES")
    assert emp_meter_b["used"] == 0.0
    assert emp_meter_b["remaining"] == 2.0
    assert emp_meter_b["state"] == "AVAILABLE"
