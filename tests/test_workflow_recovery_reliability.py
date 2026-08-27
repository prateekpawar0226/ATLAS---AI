"""Reliability and failure recovery tests for Task Workflow Engine."""

import pytest
import uuid
from sqlalchemy.orm import Session
from app.models.task import Task, TaskStep
from app.models.employee import Employee
from app.workflow.state_machine import TaskStateMachine, InvalidTransitionError


def test_task_state_machine_valid_and_invalid_transitions():
    sm = TaskStateMachine()

    # Valid transitions: must not raise
    sm.validate_task_transition("PENDING", "PLANNING")
    sm.validate_task_transition("PLANNING", "READY")
    sm.validate_task_transition("READY", "RUNNING")
    sm.validate_task_transition("RUNNING", "COMPLETED")
    sm.validate_task_transition("RUNNING", "PAUSED")
    sm.validate_task_transition("PAUSED", "RUNNING")

    # Invalid transitions: must raise InvalidTransitionError
    with pytest.raises(InvalidTransitionError):
        sm.validate_task_transition("COMPLETED", "RUNNING")

    with pytest.raises(InvalidTransitionError):
        sm.validate_task_transition("CANCELLED", "RUNNING")


def test_workflow_step_status_tracking(db_session: Session):
    emp = Employee(
        id=str(uuid.uuid4()),
        name="Task Worker",
        role="Worker",
        responsibilities="Execute workflow steps",
        system_instructions="You are a task worker.",
        status="active",
    )
    db_session.add(emp)
    db_session.flush()

    task = Task(
        id=str(uuid.uuid4()),
        organization_id=str(uuid.uuid4()),
        employee_id=emp.id,
        title="Sample Workflow",
        status="RUNNING",
        priority="MEDIUM",
    )
    db_session.add(task)
    db_session.flush()

    step = TaskStep(
        id=str(uuid.uuid4()),
        task_id=task.id,
        sequence=1,
        title="Execute Calculation",
        step_type="TOOL_EXECUTION",
        status="PENDING",
    )
    db_session.add(step)
    db_session.commit()

    # Update to COMPLETED
    step.status = "COMPLETED"
    step.output_reference = {"result": 42}
    db_session.commit()

    db_session.refresh(step)
    assert step.status == "COMPLETED"
    assert step.output_reference["result"] == 42
