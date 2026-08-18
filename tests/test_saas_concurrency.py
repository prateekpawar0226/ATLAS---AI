"""Concurrency and atomic quota reservation tests."""

import uuid
from datetime import datetime, timezone, timedelta
import pytest
from app.models.organization import Organization
from app.models.saas import QuotaReservation, UsageRecord
from app.saas.service import SaaSService
from app.saas.exceptions import QuotaExceededError, ReservationExpiredError


def test_quota_reservation_commit_and_release(db_session):
    """Verify normal reservation -> commit lifecycle and reservation -> release lifecycle."""
    org = Organization(id=str(uuid.uuid4()), name="Reservation Org", slug="reservation-org")
    db_session.add(org)
    db_session.commit()

    # Assign FREE plan (MAX_TASK_EXECUTIONS is 50)
    SaaSService.assign_plan(db_session, org.id, "FREE")

    # 1. Create reservation
    res_key = "res_key_1"
    reservation = SaaSService.reserve_quota(
        db=db_session,
        organization_id=org.id,
        metric="MAX_TASK_EXECUTIONS",
        quantity=5.0,
        reservation_key=res_key,
        timeout_seconds=60,
    )
    db_session.commit()
    assert reservation.status == "RESERVED"

    # 2. Commit reservation
    record = SaaSService.commit_reservation(
        db=db_session,
        organization_id=org.id,
        reservation_key=res_key,
        source="TASK",
    )
    db_session.commit()
    assert record.quantity == 5.0

    # 3. Create second reservation and release it
    res_key_2 = "res_key_2"
    res2 = SaaSService.reserve_quota(
        db=db_session,
        organization_id=org.id,
        metric="MAX_TASK_EXECUTIONS",
        quantity=10.0,
        reservation_key=res_key_2,
        timeout_seconds=60,
    )
    db_session.commit()
    assert res2.status == "RESERVED"

    released = SaaSService.release_reservation(db_session, org.id, res_key_2)
    db_session.commit()
    assert released is True


def test_atomic_quota_reservation_exhaustion(db_session):
    """Verify that active uncommitted reservations count toward quota and block simultaneous over-allocation."""
    org = Organization(id=str(uuid.uuid4()), name="Atomic Quota Org", slug="atomic-quota-org")
    db_session.add(org)
    db_session.commit()

    # Assign FREE plan with custom override: MAX_TASK_EXECUTIONS = 2
    SaaSService.assign_plan(db_session, org.id, "FREE")
    SaaSService.set_overrides(
        db=db_session,
        organization_id=org.id,
        quota_overrides={"MAX_TASK_EXECUTIONS": {"limit": 2, "period": "MONTHLY", "enforcement": "BLOCK"}},
    )

    # First reservation takes 1 unit -> 1 unit remaining
    res1 = SaaSService.reserve_quota(
        db=db_session,
        organization_id=org.id,
        metric="MAX_TASK_EXECUTIONS",
        quantity=1.0,
        reservation_key="atom_res_1",
    )
    db_session.commit()
    assert res1.status == "RESERVED"

    # Second reservation takes 1 unit -> 0 units remaining
    res2 = SaaSService.reserve_quota(
        db=db_session,
        organization_id=org.id,
        metric="MAX_TASK_EXECUTIONS",
        quantity=1.0,
        reservation_key="atom_res_2",
    )
    db_session.commit()
    assert res2.status == "RESERVED"

    # Third simultaneous reservation attempt MUST BE BLOCKED
    with pytest.raises(QuotaExceededError):
        SaaSService.reserve_quota(
            db=db_session,
            organization_id=org.id,
            metric="MAX_TASK_EXECUTIONS",
            quantity=1.0,
            reservation_key="atom_res_3",
        )
