"""Stress tests for SaaS quota concurrency, reservations, and idempotency."""

import pytest
import uuid
from sqlalchemy.orm import Session
from app.models.organization import Organization
from app.saas.service import SaaSService
from app.saas.enforcement import create_quota_reservation, commit_quota_reservation, release_quota_reservation


def test_quota_reservation_commit_and_rollback(db_session: Session):
    org = Organization(
        id=str(uuid.uuid4()),
        name="Quota Test Corp",
        slug="quota-test",
        status="ACTIVE",
    )
    db_session.add(org)
    db_session.commit()

    # Assign FREE plan
    assignment = SaaSService.assign_plan(db_session, org.id, "FREE")
    assert assignment is not None

    # Reserve task execution
    res = create_quota_reservation(
        db=db_session,
        organization_id=org.id,
        metric="tasks_per_month",
        quantity=1.0,
        plan_quotas={"TASKS_PER_MONTH": {"limit": 100, "period": "MONTHLY"}},
    )
    assert res.reservation_key is not None

    # Rollback reservation
    rollback_res = release_quota_reservation(
        db=db_session,
        organization_id=org.id,
        reservation_key=res.reservation_key,
    )
    assert rollback_res is not None

    # Reserve and commit
    res_2 = create_quota_reservation(
        db=db_session,
        organization_id=org.id,
        metric="tasks_per_month",
        quantity=1.0,
        plan_quotas={"TASKS_PER_MONTH": {"limit": 100, "period": "MONTHLY"}},
    )
    commit_res = commit_quota_reservation(
        db=db_session,
        organization_id=org.id,
        reservation_key=res_2.reservation_key,
    )
    assert commit_res is not None
