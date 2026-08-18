"""Unit tests for SaaS quota calculations, periods, limits, and enforcement."""

import uuid
from datetime import datetime, timezone
import pytest
from app.models.organization import Organization
from app.saas.service import SaaSService
from app.saas.quotas import (
    get_period_bucket,
    get_period_date_range,
    evaluate_quota_state,
)
from app.saas.exceptions import QuotaExceededError


def test_period_bucket_generation():
    """Verify deterministic UTC bucket key generation across periods."""
    fixed_time = datetime(2026, 8, 18, 12, 0, 0, tzinfo=timezone.utc)

    assert get_period_bucket("LIFETIME", fixed_time) == "LIFETIME"
    assert get_period_bucket("DAILY", fixed_time) == "2026-08-18"
    assert get_period_bucket("WEEKLY", fixed_time).startswith("2026-W")
    assert get_period_bucket("MONTHLY", fixed_time) == "2026-08"


def test_quota_state_evaluator():
    """Verify state transitions: AVAILABLE -> WARNING -> EXHAUSTED / BLOCKED."""
    # Available (<80%)
    state, rem, pct = evaluate_quota_state(limit=100.0, used=50.0)
    assert state == "AVAILABLE"
    assert rem == 50.0
    assert pct == 50.0

    # Warning (>=80% and <100%)
    state, rem, pct = evaluate_quota_state(limit=100.0, used=85.0)
    assert state == "WARNING"
    assert rem == 15.0
    assert pct == 85.0

    # Blocked (>=100% and policy=BLOCK)
    state, rem, pct = evaluate_quota_state(limit=100.0, used=100.0, enforcement_policy="BLOCK")
    assert state == "BLOCKED"
    assert rem == 0.0
    assert pct == 100.0

    # Unlimited
    state, rem, pct = evaluate_quota_state(limit=-1.0, used=5000.0)
    assert state == "AVAILABLE"
    assert rem == -1.0


def test_quota_enforcement_and_exhaustion(db_session):
    """Verify quota checks pass within limits and raise QuotaExceededError upon exhaustion."""
    org = Organization(id=str(uuid.uuid4()), name="Quota Enforcement Org", slug="quota-enf-org")
    db_session.add(org)
    db_session.commit()

    # Assign FREE plan (MAX_AI_EMPLOYEES limit is 2)
    SaaSService.assign_plan(db_session, org.id, "FREE")

    # Check 1 employee: should pass
    res = SaaSService.enforce_quota_limit(db_session, org.id, "MAX_AI_EMPLOYEES", requested_quantity=1.0)
    assert res["limit"] == 2.0
    assert res["used"] == 0.0

    # Record 2 employees consumed
    SaaSService.record_usage(
        db=db_session,
        organization_id=org.id,
        metric="MAX_AI_EMPLOYEES",
        quantity=2.0,
        period="LIFETIME",
        source="EMPLOYEE",
    )
    db_session.commit()

    # Next attempt should be blocked
    with pytest.raises(QuotaExceededError) as exc_info:
        SaaSService.enforce_quota_limit(db_session, org.id, "MAX_AI_EMPLOYEES", requested_quantity=1.0)

    assert exc_info.value.quota_key == "MAX_AI_EMPLOYEES"
    assert exc_info.value.limit == 2.0
    assert exc_info.value.used == 2.0
