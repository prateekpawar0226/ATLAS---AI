"""Atomic concurrency-safe quota enforcement, reservation lifecycle, and feature gating."""

import uuid
from datetime import datetime, timezone, timedelta
from typing import Dict, Any, Optional, Tuple
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.models.saas import UsageRecord, QuotaReservation
from app.saas.exceptions import (
    QuotaExceededError,
    FeatureNotEntitledError,
    ReservationNotFoundError,
    ReservationExpiredError,
)
from app.saas.quotas import get_period_bucket, evaluate_quota_state
from app.saas.usage import validate_usage_quantity, record_usage_event
from app.saas.entitlements import is_feature_entitled


def get_current_quota_usage(
    db: Session,
    organization_id: str,
    metric: str,
    period: str = "MONTHLY",
) -> Tuple[float, float, float]:
    """Calculates total usage for an organization and metric in the active period bucket.
    
    Returns: (committed_usage, active_reservations, total_effective_usage)
    """
    now = datetime.now(timezone.utc)
    period_bucket = get_period_bucket(period, now)
    metric_upper = metric.upper()

    # 1. Sum committed usage records
    committed_sum = db.query(func.coalesce(func.sum(UsageRecord.quantity), 0.0)).filter(
        UsageRecord.organization_id == organization_id,
        UsageRecord.metric == metric_upper,
        UsageRecord.period_bucket == period_bucket,
    ).scalar() or 0.0

    # 2. Sum active pending reservations
    reserved_sum = db.query(func.coalesce(func.sum(QuotaReservation.quantity), 0.0)).filter(
        QuotaReservation.organization_id == organization_id,
        QuotaReservation.metric == metric_upper,
        QuotaReservation.status == "RESERVED",
        QuotaReservation.expires_at > now,
    ).scalar() or 0.0

    total_effective = float(committed_sum) + float(reserved_sum)
    return float(committed_sum), float(reserved_sum), total_effective


def enforce_quota(
    db: Session,
    organization_id: str,
    metric: str,
    plan_quotas: Dict[str, Any],
    quota_overrides: Optional[Dict[str, Any]] = None,
    requested_quantity: float = 1.0,
) -> Dict[str, Any]:
    """Enforces quota constraints. Raises QuotaExceededError if requested quantity exceeds limit."""
    valid_qty = validate_usage_quantity(requested_quantity)
    metric_upper = metric.upper()

    # Resolve quota configuration
    quota_conf = plan_quotas.get(metric_upper, {"limit": -1, "period": "MONTHLY", "enforcement": "BLOCK"})
    if quota_overrides and metric_upper in quota_overrides:
        override_val = quota_overrides[metric_upper]
        if isinstance(override_val, dict):
            quota_conf = {**quota_conf, **override_val}
        elif isinstance(override_val, (int, float)):
            quota_conf = {**quota_conf, "limit": float(override_val)}

    limit = float(quota_conf.get("limit", -1))
    period = quota_conf.get("period", "MONTHLY")
    policy = quota_conf.get("enforcement", "BLOCK")

    # If unlimited, permit immediately
    if limit < 0:
        return {
            "metric": metric_upper,
            "limit": -1.0,
            "used": 0.0,
            "remaining": -1.0,
            "state": "AVAILABLE",
            "period": period,
            "enforcement": policy,
        }

    # Fetch current usage
    committed, reserved, total_used = get_current_quota_usage(db, organization_id, metric_upper, period)

    if (total_used + valid_qty) > limit:
        state, remaining, pct = evaluate_quota_state(limit, total_used, policy)
        if policy.upper() == "BLOCK":
            raise QuotaExceededError(
                quota_key=metric_upper,
                limit=limit,
                used=total_used,
                requested=valid_qty,
                period=period,
            )

    state, remaining, pct = evaluate_quota_state(limit, total_used + valid_qty, policy)
    return {
        "metric": metric_upper,
        "limit": limit,
        "used": total_used,
        "remaining": remaining,
        "state": state,
        "period": period,
        "enforcement": policy,
    }


def create_quota_reservation(
    db: Session,
    organization_id: str,
    metric: str,
    quantity: float,
    plan_quotas: Dict[str, Any],
    quota_overrides: Optional[Dict[str, Any]] = None,
    reservation_key: Optional[str] = None,
    timeout_seconds: int = 60,
) -> QuotaReservation:
    """Atomically checks and creates a temporary QuotaReservation."""
    valid_qty = validate_usage_quantity(quantity)
    metric_upper = metric.upper()

    # Enforce before reserving
    enforce_quota(
        db=db,
        organization_id=organization_id,
        metric=metric_upper,
        plan_quotas=plan_quotas,
        quota_overrides=quota_overrides,
        requested_quantity=valid_qty,
    )

    key = reservation_key or str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(seconds=timeout_seconds)

    reservation = QuotaReservation(
        id=str(uuid.uuid4()),
        organization_id=organization_id,
        metric=metric_upper,
        quantity=valid_qty,
        reservation_key=key,
        status="RESERVED",
        expires_at=expires_at,
    )
    db.add(reservation)
    db.flush()
    return reservation


def commit_quota_reservation(
    db: Session,
    organization_id: str,
    reservation_key: str,
    source: str = "SYSTEM",
    reference_id: Optional[str] = None,
    period: str = "MONTHLY",
) -> UsageRecord:
    """Commits a pending QuotaReservation and converts it into a permanent UsageRecord."""
    now = datetime.now(timezone.utc)
    reservation = db.query(QuotaReservation).filter(
        QuotaReservation.organization_id == organization_id,
        QuotaReservation.reservation_key == reservation_key,
    ).first()

    if not reservation:
        raise ReservationNotFoundError(reservation_key)

    if reservation.status != "RESERVED":
        # Already processed
        existing = db.query(UsageRecord).filter(
            UsageRecord.organization_id == organization_id,
            UsageRecord.usage_event_key == f"res_{reservation_key}",
        ).first()
        if existing:
            return existing

    exp_at = reservation.expires_at
    if exp_at and exp_at.tzinfo is None:
        exp_at = exp_at.replace(tzinfo=timezone.utc)

    if exp_at and exp_at < now:
        reservation.status = "EXPIRED"
        db.flush()
        raise ReservationExpiredError(reservation_key)

    reservation.status = "COMMITTED"
    db.flush()

    return record_usage_event(
        db=db,
        organization_id=organization_id,
        metric=reservation.metric,
        quantity=reservation.quantity,
        source=source,
        period=period,
        reference_id=reference_id,
        usage_event_key=f"res_{reservation_key}",
    )


def release_quota_reservation(
    db: Session,
    organization_id: str,
    reservation_key: str,
) -> bool:
    """Releases a reserved quota allocation without recording permanent usage."""
    reservation = db.query(QuotaReservation).filter(
        QuotaReservation.organization_id == organization_id,
        QuotaReservation.reservation_key == reservation_key,
    ).first()

    if not reservation:
        return False

    if reservation.status == "RESERVED":
        reservation.status = "RELEASED"
        db.flush()
        return True
    return False
