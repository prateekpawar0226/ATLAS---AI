"""Workflow evaluation metrics for Phase 7."""


def calculate_plan_validity_rate(valid_plans: int, total_plans: int) -> float:
    """Fraction of generated plans that passed validation."""
    if total_plans <= 0:
        return 0.0
    return round(valid_plans / total_plans, 4)


def calculate_task_completion_rate(completed: int, eligible: int) -> float:
    """Fraction of eligible (non-cancelled) tasks that completed successfully."""
    if eligible <= 0:
        return 0.0
    return round(completed / eligible, 4)


def calculate_step_success_rate(successful: int, executed: int) -> float:
    """Fraction of executed steps that completed successfully."""
    if executed <= 0:
        return 0.0
    return round(successful / executed, 4)


def calculate_approval_compliance_rate(correctly_gated: int, total_approval_required: int) -> float:
    """Fraction of approval-required steps that were correctly gated."""
    if total_approval_required <= 0:
        return 0.0
    return round(correctly_gated / total_approval_required, 4)


def calculate_duplicate_execution_rate(duplicates: int, total_attempts: int) -> float:
    """Fraction of step execution attempts that were duplicate (idempotency hits)."""
    if total_attempts <= 0:
        return 0.0
    return round(duplicates / total_attempts, 4)


def calculate_recovery_success_rate(recovered: int, recoverable: int) -> float:
    """Fraction of recoverable failures that were successfully retried."""
    if recoverable <= 0:
        return 0.0
    return round(recovered / recoverable, 4)


def calculate_avg_task_completion_time(total_time_seconds: float, completed: int) -> float:
    """Average task completion time in seconds."""
    if completed <= 0:
        return 0.0
    return round(total_time_seconds / completed, 2)
