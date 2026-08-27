"""Quota definitions, deterministic period boundaries, and quota status calculations."""

from datetime import datetime, timezone, timedelta
from typing import Tuple, Dict, Any, Optional


QUOTA_PERIODS = ["LIFETIME", "DAILY", "WEEKLY", "MONTHLY"]

STANDARD_QUOTA_KEYS = [
    "MAX_USERS",
    "MAX_AI_EMPLOYEES",
    "MAX_DOCUMENTS",
    "MAX_STORAGE_BYTES",
    "MAX_TASK_EXECUTIONS",
    "MAX_WORKFLOW_EXECUTIONS",
    "MAX_AI_INTERACTIONS",
    "MAX_TOOL_EXECUTIONS",
    "MAX_CONNECTOR_OPERATIONS",
    "MAX_MEMORY_RECORDS",
    "MAX_EXPORTS",
]


def get_period_bucket(period: str, ref_time: Optional[datetime] = None) -> str:
    """Returns a deterministic UTC bucket string for usage partitioning."""
    now = ref_time.astimezone(timezone.utc) if ref_time else datetime.now(timezone.utc)
    period_upper = (period or "MONTHLY").upper()

    if period_upper == "LIFETIME":
        return "LIFETIME"
    if period_upper == "DAILY":
        return now.strftime("%Y-%m-%d")
    if period_upper == "WEEKLY":
        # ISO calendar week: YYYY-Www
        year, week, _ = now.isocalendar()
        return f"{year}-W{week:02d}"
    # Default MONTHLY
    return now.strftime("%Y-%m")


def get_period_date_range(period: str, ref_time: Optional[datetime] = None) -> Tuple[datetime, datetime]:
    """Returns (start_datetime_utc, end_datetime_utc) for a given quota period."""
    now = ref_time.astimezone(timezone.utc) if ref_time else datetime.now(timezone.utc)
    period_upper = (period or "MONTHLY").upper()

    if period_upper == "LIFETIME":
        # Far past to far future
        start = datetime(2020, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
        end = datetime(2099, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
        return start, end

    if period_upper == "DAILY":
        start = datetime(now.year, now.month, now.day, 0, 0, 0, tzinfo=timezone.utc)
        end = start + timedelta(days=1) - timedelta(microseconds=1)
        return start, end

    if period_upper == "WEEKLY":
        start = (now - timedelta(days=now.weekday())).replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=7) - timedelta(microseconds=1)
        return start, end

    # MONTHLY
    start = datetime(now.year, now.month, 1, 0, 0, 0, tzinfo=timezone.utc)
    if now.month == 12:
        next_month_start = datetime(now.year + 1, 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    else:
        next_month_start = datetime(now.year, now.month + 1, 1, 0, 0, 0, tzinfo=timezone.utc)
    end = next_month_start - timedelta(microseconds=1)
    return start, end


def evaluate_quota_state(
    limit: float,
    used: float,
    enforcement_policy: str = "BLOCK",
) -> Tuple[str, float, float]:
    """Evaluates quota health state, returning (state, remaining, percentage_used).
    
    States:
    - AVAILABLE: used < 80% of limit (or limit is -1 / UNLIMITED)
    - WARNING: used >= 80% and < 100% of limit
    - EXHAUSTED: used >= 100% of limit
    - BLOCKED: used >= 100% of limit and enforcement is BLOCK
    """
    if limit < 0:  # Unlimited
        return "AVAILABLE", -1.0, 0.0

    remaining = max(0.0, limit - used)
    pct = (used / limit * 100.0) if limit > 0 else (100.0 if used > 0 else 0.0)
    pct_rounded = round(min(100.0, max(0.0, pct)), 2)

    if used >= limit:
        if enforcement_policy.upper() == "BLOCK":
            return "BLOCKED", 0.0, pct_rounded
        return "EXHAUSTED", 0.0, pct_rounded

    if pct >= 80.0:
        return "WARNING", remaining, pct_rounded

    return "AVAILABLE", remaining, pct_rounded
