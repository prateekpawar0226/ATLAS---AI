"""Deterministic metric calculations, statistical aggregates, and scoring formulas for ATLAS Analytics."""

import math
from typing import Dict, List, Optional, Union
from app.core.config import settings


def calculate_rate(numerator: Union[int, float], denominator: Union[int, float], default: float = 0.0) -> float:
    """Calculates a ratio/rate with safe zero-denominator protection, rounded to 4 decimal places."""
    if denominator <= 0:
        return default
    rate = float(numerator) / float(denominator)
    return round(max(0.0, min(1.0, rate)), 4)


def calculate_percentage_delta(current: Union[int, float], previous: Union[int, float]) -> Optional[float]:
    """Calculates percentage change between current and previous values.
    
    Returns None if both are 0, +100.0 if previous is 0 and current > 0, -100.0 if current is 0 and previous > 0,
    otherwise ((current - previous) / previous) * 100.0.
    """
    c = float(current)
    p = float(previous)
    if p == 0.0:
        if c == 0.0:
            return 0.0
        return 100.0 if c > 0 else -100.0
    delta = ((c - p) / abs(p)) * 100.0
    return round(delta, 2)


def calculate_percentiles(
    values: List[float],
    min_samples: int = settings.ANALYTICS_MIN_SAMPLES_FOR_PERCENTILES,
) -> Dict[str, Optional[float]]:
    """Calculates average, median (P50), and P95 latency percentiles.
    
    If sample count is less than min_samples, returns null for median and P95 to avoid false precision.
    """
    if not values:
        return {"avg": None, "median": None, "p95": None, "sample_count": 0}

    count = len(values)
    avg_val = round(sum(values) / count, 2)

    if count < min_samples:
        return {
            "avg": avg_val,
            "median": None,
            "p95": None,
            "sample_count": count,
        }

    sorted_vals = sorted(values)
    # Median
    mid = count // 2
    if count % 2 == 1:
        median_val = sorted_vals[mid]
    else:
        median_val = (sorted_vals[mid - 1] + sorted_vals[mid]) / 2.0

    # P95
    p95_idx = int(math.ceil(0.95 * count)) - 1
    p95_idx = max(0, min(p95_idx, count - 1))
    p95_val = sorted_vals[p95_idx]

    return {
        "avg": avg_val,
        "median": round(float(median_val), 2),
        "p95": round(float(p95_val), 2),
        "sample_count": count,
    }


def calculate_employee_effectiveness_score(
    completion_rate: float,
    failure_rate: float,
    tool_success_rate: float,
    guardrail_incident_rate: float,
    approval_efficiency: float,
) -> float:
    """Calculates the transparent, deterministic ATLAS Employee Effectiveness Score (0.0 to 1.0).
    
    Formula:
      Score = (0.35 * completion_rate) +
              (0.20 * (1.0 - failure_rate)) +
              (0.15 * tool_success_rate) +
              (0.15 * (1.0 - guardrail_incident_rate)) +
              (0.15 * approval_efficiency)
    """
    score = (
        (0.35 * max(0.0, min(1.0, completion_rate)))
        + (0.20 * max(0.0, min(1.0, 1.0 - failure_rate)))
        + (0.15 * max(0.0, min(1.0, tool_success_rate)))
        + (0.15 * max(0.0, min(1.0, 1.0 - guardrail_incident_rate)))
        + (0.15 * max(0.0, min(1.0, approval_efficiency)))
    )
    return round(max(0.0, min(1.0, score)), 4)


def calculate_operational_reliability_score(
    ai_reliability: float,
    workflow_reliability: float,
    tool_reliability: float,
    connector_reliability: float,
    safety_reliability: float,
) -> float:
    """Calculates the composite ATLAS Operational Reliability Score (0.0 to 1.0).
    
    Formula:
      Score = (0.30 * AI) + (0.25 * Workflow) + (0.15 * Tool) + (0.15 * Connector) + (0.15 * Safety)
    """
    score = (
        (0.30 * max(0.0, min(1.0, ai_reliability)))
        + (0.25 * max(0.0, min(1.0, workflow_reliability)))
        + (0.15 * max(0.0, min(1.0, tool_reliability)))
        + (0.15 * max(0.0, min(1.0, connector_reliability)))
        + (0.15 * max(0.0, min(1.0, safety_reliability)))
    )
    return round(max(0.0, min(1.0, score)), 4)


def calculate_automation_rate(total_completed: int, tasks_requiring_approval: int) -> float:
    """Calculates automation rate: tasks completed without human approval / total completed tasks."""
    if total_completed <= 0:
        return 1.0
    completed_without_approval = max(0, total_completed - tasks_requiring_approval)
    return calculate_rate(completed_without_approval, total_completed, default=1.0)
