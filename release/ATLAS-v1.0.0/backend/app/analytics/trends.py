"""Trend calculation engine computing period-over-period deltas and directional shifts."""

from typing import Any, Dict
from app.analytics.metrics import calculate_percentage_delta


def build_trend_item(current: float, previous: float) -> Dict[str, Any]:
    """Constructs a standard trend dictionary containing current, previous, absolute diff, and percentage diff."""
    abs_diff = round(current - previous, 4)
    pct_diff = calculate_percentage_delta(current, previous)
    return {
        "current": current,
        "previous": previous,
        "absolute_change": abs_diff,
        "percentage_change": pct_diff,
    }


def compute_trends(
    current_metrics: Dict[str, float],
    previous_metrics: Dict[str, float],
) -> Dict[str, Dict[str, Any]]:
    """Calculates comparative trends across a set of named metric keys."""
    trends: Dict[str, Dict[str, Any]] = {}
    for key, cur_val in current_metrics.items():
        prev_val = previous_metrics.get(key, 0.0)
        trends[key] = build_trend_item(cur_val, prev_val)
    return trends
