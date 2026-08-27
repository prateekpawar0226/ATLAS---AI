"""Time window resolution, validation, and comparative period computation for analytics."""

from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Optional, Tuple
from app.analytics.exceptions import InvalidTimeWindowError
from app.core.config import settings


class TimeWindowEnum(str, Enum):
    TODAY = "today"
    LAST_7_DAYS = "last_7_days"
    LAST_30_DAYS = "last_30_days"
    LAST_90_DAYS = "last_90_days"
    CUSTOM = "custom"


def resolve_time_window(
    window: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
) -> Tuple[datetime, datetime]:
    """Resolves and validates a time window into a pair of UTC (start_time, end_time) datetimes.
    
    Enforces maximum analytics date range (90 days default) and chronological order.
    """
    now = datetime.now(timezone.utc)
    target_window = (window or settings.ANALYTICS_DEFAULT_TIME_WINDOW).lower()

    if target_window == TimeWindowEnum.TODAY.value:
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = now
        return start, end

    elif target_window == TimeWindowEnum.LAST_7_DAYS.value:
        start = now - timedelta(days=7)
        end = now
        return start, end

    elif target_window == TimeWindowEnum.LAST_30_DAYS.value:
        start = now - timedelta(days=30)
        end = now
        return start, end

    elif target_window == TimeWindowEnum.LAST_90_DAYS.value:
        start = now - timedelta(days=90)
        end = now
        return start, end

    elif target_window == TimeWindowEnum.CUSTOM.value or start_date is not None or end_date is not None:
        if not start_date or not end_date:
            raise InvalidTimeWindowError(
                "Both start_date and end_date are required when using custom time window."
            )

        # Ensure timezone-aware UTC
        if start_date.tzinfo is None:
            start_date = start_date.replace(tzinfo=timezone.utc)
        else:
            start_date = start_date.astimezone(timezone.utc)

        if end_date.tzinfo is None:
            end_date = end_date.replace(tzinfo=timezone.utc)
        else:
            end_date = end_date.astimezone(timezone.utc)

        if start_date > end_date:
            raise InvalidTimeWindowError("start_date cannot be greater than end_date.")

        max_days = settings.ANALYTICS_MAX_RANGE_DAYS
        if (end_date - start_date).total_seconds() > max_days * 86400:
            raise InvalidTimeWindowError(
                f"Requested date range exceeds maximum allowed range of {max_days} days."
            )

        return start_date, end_date

    else:
        raise InvalidTimeWindowError(
            f"Invalid time window '{window}'. Allowed values: today, last_7_days, last_30_days, last_90_days, custom."
        )


def get_previous_comparable_period(
    start_date: datetime,
    end_date: datetime,
) -> Tuple[datetime, datetime]:
    """Computes the immediately preceding contiguous time window of equal duration."""
    duration = end_date - start_date
    prev_end = start_date
    prev_start = start_date - duration
    return prev_start, prev_end
