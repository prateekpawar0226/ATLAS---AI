"""Idempotent usage recording, metric validation, and accounting logic."""

import math
import uuid
from datetime import datetime, timezone
from typing import Optional
from sqlalchemy.orm import Session
from app.models.saas import UsageRecord
from app.saas.exceptions import InvalidUsageQuantityError
from app.saas.quotas import get_period_bucket


MAX_ALLOWABLE_QUANTITY = 1_000_000_000.0


def validate_usage_quantity(quantity: float) -> float:
    """Validates that usage quantity is positive, finite, and within allowable bounds."""
    if quantity is None or not isinstance(quantity, (int, float)):
        raise InvalidUsageQuantityError(quantity, "Quantity must be a numeric value.")
    if math.isnan(quantity) or math.isinf(quantity):
        raise InvalidUsageQuantityError(quantity, "Quantity cannot be NaN or Infinite.")
    if quantity <= 0:
        raise InvalidUsageQuantityError(quantity, "Quantity must be strictly greater than zero.")
    if quantity > MAX_ALLOWABLE_QUANTITY:
        raise InvalidUsageQuantityError(quantity, f"Quantity exceeds maximum allowable limit of {MAX_ALLOWABLE_QUANTITY}.")
    return float(quantity)


def record_usage_event(
    db: Session,
    organization_id: str,
    metric: str,
    quantity: float,
    source: str,
    period: str = "MONTHLY",
    reference_id: Optional[str] = None,
    usage_event_key: Optional[str] = None,
    occurred_at: Optional[datetime] = None,
) -> UsageRecord:
    """Idempotently records a usage event for an organization.
    
    If a record with the same (organization_id, usage_event_key) already exists,
    it returns the existing record without incrementing/double-counting usage.
    """
    valid_qty = validate_usage_quantity(quantity)
    timestamp = occurred_at.astimezone(timezone.utc) if occurred_at else datetime.now(timezone.utc)
    period_bucket = get_period_bucket(period, timestamp)

    # Check idempotency if event key provided
    if usage_event_key:
        existing = db.query(UsageRecord).filter(
            UsageRecord.organization_id == organization_id,
            UsageRecord.usage_event_key == usage_event_key,
        ).first()
        if existing:
            return existing

    record = UsageRecord(
        id=str(uuid.uuid4()),
        organization_id=organization_id,
        metric=metric.upper(),
        quantity=valid_qty,
        source=source.upper(),
        reference_id=reference_id,
        usage_event_key=usage_event_key,
        period_bucket=period_bucket,
        occurred_at=timestamp,
    )
    db.add(record)
    db.flush()
    return record
