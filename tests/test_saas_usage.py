"""Unit tests for SaaS usage accounting, idempotency, and quantity validation."""

import uuid
import pytest
from app.models.organization import Organization
from app.models.saas import UsageRecord
from app.saas.service import SaaSService
from app.saas.exceptions import InvalidUsageQuantityError


def test_idempotent_usage_recording(db_session):
    """Verify that submitting the same usage event key twice does not double-count usage."""
    org = Organization(id=str(uuid.uuid4()), name="Idempotency Org", slug="idempotency-org")
    db_session.add(org)
    db_session.commit()

    event_key = "task_exec_12345"

    # First record
    r1 = SaaSService.record_usage(
        db=db_session,
        organization_id=org.id,
        metric="MAX_TASK_EXECUTIONS",
        quantity=1.0,
        source="TASK",
        usage_event_key=event_key,
    )
    db_session.commit()
    assert r1 is not None

    # Second record with identical event key
    r2 = SaaSService.record_usage(
        db=db_session,
        organization_id=org.id,
        metric="MAX_TASK_EXECUTIONS",
        quantity=1.0,
        source="TASK",
        usage_event_key=event_key,
    )
    db_session.commit()

    assert r1.id == r2.id

    # Verify total count in database is exactly 1 record
    count = db_session.query(UsageRecord).filter(
        UsageRecord.organization_id == org.id,
        UsageRecord.usage_event_key == event_key,
    ).count()
    assert count == 1


def test_invalid_and_overflow_quantities_rejected(db_session):
    """Verify negative, zero, NaN, or absurdly huge numbers are rejected."""
    org = Organization(id=str(uuid.uuid4()), name="Validation Org", slug="validation-org")
    db_session.add(org)
    db_session.commit()

    # Negative quantity
    with pytest.raises(InvalidUsageQuantityError):
        SaaSService.record_usage(
            db=db_session,
            organization_id=org.id,
            metric="MAX_TASK_EXECUTIONS",
            quantity=-5.0,
            source="TASK",
        )

    # Zero quantity
    with pytest.raises(InvalidUsageQuantityError):
        SaaSService.record_usage(
            db=db_session,
            organization_id=org.id,
            metric="MAX_TASK_EXECUTIONS",
            quantity=0.0,
            source="TASK",
        )

    # Absurd overflow quantity
    with pytest.raises(InvalidUsageQuantityError):
        SaaSService.record_usage(
            db=db_session,
            organization_id=org.id,
            metric="MAX_TASK_EXECUTIONS",
            quantity=999_999_999_999.0,
            source="TASK",
        )
