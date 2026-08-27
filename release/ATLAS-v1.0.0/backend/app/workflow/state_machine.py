"""Task and step state machine governing all legal lifecycle transitions."""

from typing import Dict, FrozenSet


class InvalidTransitionError(Exception):
    """Raised when a state transition is not permitted by the state machine."""
    pass


# ──────────────────────────────────────────────────────────────
# Task Status Transitions
# ──────────────────────────────────────────────────────────────

TASK_TRANSITIONS: Dict[str, FrozenSet[str]] = {
    "PENDING":            frozenset({"PLANNING", "CANCELLED"}),
    "PLANNING":           frozenset({"READY", "FAILED", "CANCELLED"}),
    "READY":              frozenset({"RUNNING", "CANCELLED"}),
    "RUNNING":            frozenset({"WAITING_APPROVAL", "PAUSED", "COMPLETED", "FAILED", "CANCELLED"}),
    "WAITING_APPROVAL":   frozenset({"RUNNING", "PAUSED", "FAILED", "CANCELLED"}),
    "PAUSED":             frozenset({"RUNNING", "CANCELLED"}),
    "COMPLETED":          frozenset(),
    "FAILED":             frozenset(),
    "CANCELLED":          frozenset(),
}

TASK_TERMINAL_STATES = frozenset({"COMPLETED", "FAILED", "CANCELLED"})

# ──────────────────────────────────────────────────────────────
# Step Status Transitions
# ──────────────────────────────────────────────────────────────

STEP_TRANSITIONS: Dict[str, FrozenSet[str]] = {
    "PENDING":            frozenset({"READY", "SKIPPED", "CANCELLED"}),
    "READY":              frozenset({"RUNNING", "SKIPPED", "CANCELLED"}),
    "RUNNING":            frozenset({"WAITING_APPROVAL", "COMPLETED", "FAILED", "CANCELLED"}),
    "WAITING_APPROVAL":   frozenset({"RUNNING", "COMPLETED", "FAILED", "CANCELLED"}),
    "COMPLETED":          frozenset(),
    "FAILED":             frozenset({"READY"}),   # Retry path: FAILED → READY → RUNNING
    "SKIPPED":            frozenset(),
    "CANCELLED":          frozenset(),
}

STEP_TERMINAL_STATES = frozenset({"COMPLETED", "FAILED", "SKIPPED", "CANCELLED"})


class TaskStateMachine:
    """Validates and enforces legal state transitions for tasks and steps."""

    @staticmethod
    def validate_task_transition(current_status: str, target_status: str) -> None:
        """Raises InvalidTransitionError if the transition is not allowed."""
        allowed = TASK_TRANSITIONS.get(current_status, frozenset())
        if target_status not in allowed:
            raise InvalidTransitionError(
                f"Task transition '{current_status}' → '{target_status}' is not permitted. "
                f"Allowed: {sorted(allowed) if allowed else 'none (terminal state)'}."
            )

    @staticmethod
    def validate_step_transition(current_status: str, target_status: str) -> None:
        """Raises InvalidTransitionError if the step transition is not allowed."""
        allowed = STEP_TRANSITIONS.get(current_status, frozenset())
        if target_status not in allowed:
            raise InvalidTransitionError(
                f"Step transition '{current_status}' → '{target_status}' is not permitted. "
                f"Allowed: {sorted(allowed) if allowed else 'none (terminal state)'}."
            )

    @staticmethod
    def is_task_terminal(status: str) -> bool:
        return status in TASK_TERMINAL_STATES

    @staticmethod
    def is_step_terminal(status: str) -> bool:
        return status in STEP_TERMINAL_STATES
