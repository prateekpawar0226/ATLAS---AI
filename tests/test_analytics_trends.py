"""Unit tests for time window resolution, custom ranges, and comparative trends calculation."""

from datetime import datetime, timedelta, timezone
import pytest
from app.analytics.exceptions import InvalidTimeWindowError
from app.analytics.time_windows import resolve_time_window, get_previous_comparable_period
from app.analytics.trends import compute_trends


def test_resolve_standard_time_windows():
    s_today, e_today = resolve_time_window("today")
    assert s_today <= e_today

    s_7d, e_7d = resolve_time_window("last_7_days")
    assert round((e_7d - s_7d).total_seconds() / 86400) == 7

    s_30d, e_30d = resolve_time_window("last_30_days")
    assert round((e_30d - s_30d).total_seconds() / 86400) == 30

    s_90d, e_90d = resolve_time_window("last_90_days")
    assert round((e_90d - s_90d).total_seconds() / 86400) == 90


def test_resolve_custom_and_invalid_time_windows():
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=15)
    end = now

    s_res, e_res = resolve_time_window("custom", start_date=start, end_date=end)
    assert s_res == start
    assert e_res == end

    # Invalid window string
    with pytest.raises(InvalidTimeWindowError):
        resolve_time_window("last_500_days")

    # Inverted dates
    with pytest.raises(InvalidTimeWindowError):
        resolve_time_window("custom", start_date=now, end_date=now - timedelta(days=5))

    # Range > 90 days
    with pytest.raises(InvalidTimeWindowError):
        resolve_time_window("custom", start_date=now - timedelta(days=95), end_date=now)


def test_get_previous_comparable_period():
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=30)
    end = now

    prev_start, prev_end = get_previous_comparable_period(start, end)
    assert prev_end == start
    assert round((prev_end - prev_start).total_seconds() / 86400) == 30


def test_compute_trends():
    cur = {"completed_tasks": 20.0, "failed_tasks": 2.0}
    prev = {"completed_tasks": 10.0, "failed_tasks": 4.0}

    trends = compute_trends(cur, prev)
    assert trends["completed_tasks"]["current"] == 20.0
    assert trends["completed_tasks"]["previous"] == 10.0
    assert trends["completed_tasks"]["absolute_change"] == 10.0
    assert trends["completed_tasks"]["percentage_change"] == 100.0

    assert trends["failed_tasks"]["current"] == 2.0
    assert trends["failed_tasks"]["previous"] == 4.0
    assert trends["failed_tasks"]["absolute_change"] == -2.0
    assert trends["failed_tasks"]["percentage_change"] == -50.0
