"""Tests for Phase 7 Task, TaskStep, and Approval database models."""

import pytest
from app.models.task import Task, TaskStep, Approval
from app.models.employee import Employee
from app.workflow.state_machine import (
    TaskStateMachine,
    InvalidTransitionError,
    TASK_TERMINAL_STATES,
    STEP_TERMINAL_STATES,
)


class TestTaskModel:
    """Task model creation and relationships."""

    def test_create_task(self, db_session, sample_employee):
        task = Task(
            employee_id=sample_employee.id,
            title="Test Task",
            description="Testing task creation",
            status="PENDING",
            priority="MEDIUM",
        )
        db_session.add(task)
        db_session.commit()
        db_session.refresh(task)

        assert task.id is not None
        assert task.employee_id == sample_employee.id
        assert task.title == "Test Task"
        assert task.status == "PENDING"
        assert task.priority == "MEDIUM"
        assert task.total_steps == 0
        assert task.completed_steps == 0
        assert task.created_at is not None

    def test_task_employee_relationship(self, db_session, sample_employee):
        task = Task(
            employee_id=sample_employee.id,
            title="Relationship Test",
            status="PENDING",
        )
        db_session.add(task)
        db_session.commit()
        db_session.refresh(task)

        assert task.employee is not None
        assert task.employee.id == sample_employee.id

    def test_task_step_relationship(self, db_session, sample_employee):
        task = Task(employee_id=sample_employee.id, title="Step Rel Test", status="PENDING")
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id,
            sequence=1,
            title="Step 1",
            step_type="VERIFICATION",
            status="PENDING",
        )
        db_session.add(step)
        db_session.commit()
        db_session.refresh(task)

        assert len(task.steps) == 1
        assert task.steps[0].title == "Step 1"


class TestTaskStepModel:
    """TaskStep model creation and fields."""

    def test_create_step(self, db_session, sample_employee):
        task = Task(employee_id=sample_employee.id, title="Step Test", status="PENDING")
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id,
            sequence=1,
            title="Knowledge Retrieval Step",
            step_type="KNOWLEDGE_RETRIEVAL",
            status="PENDING",
            risk_level="LOW",
            requires_approval=False,
            max_retries=3,
        )
        db_session.add(step)
        db_session.commit()
        db_session.refresh(step)

        assert step.id is not None
        assert step.task_id == task.id
        assert step.sequence == 1
        assert step.step_type == "KNOWLEDGE_RETRIEVAL"
        assert step.retry_count == 0
        assert step.max_retries == 3

    def test_step_with_tool(self, db_session, sample_employee):
        task = Task(employee_id=sample_employee.id, title="Tool Step Test", status="PENDING")
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id,
            sequence=1,
            title="Calculator Step",
            step_type="TOOL_EXECUTION",
            tool_name="calculator",
            status="PENDING",
        )
        db_session.add(step)
        db_session.commit()

        assert step.tool_name == "calculator"


class TestApprovalModel:
    """Approval model creation and relationships."""

    def test_create_approval(self, db_session, sample_employee):
        task = Task(employee_id=sample_employee.id, title="Approval Test", status="PENDING")
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id, sequence=1, title="Approval Step",
            step_type="TOOL_EXECUTION", status="WAITING_APPROVAL",
            requires_approval=True, risk_level="HIGH",
        )
        db_session.add(step)
        db_session.commit()

        approval = Approval(
            task_id=task.id,
            step_id=step.id,
            decision="PENDING",
            action_summary="Execute high-risk tool",
            risk_level="HIGH",
        )
        db_session.add(approval)
        db_session.commit()
        db_session.refresh(approval)

        assert approval.id is not None
        assert approval.decision == "PENDING"
        assert approval.task_id == task.id
        assert approval.step_id == step.id


class TestTaskStateMachine:
    """State machine transition validation."""

    def test_valid_task_transitions(self):
        TaskStateMachine.validate_task_transition("PENDING", "PLANNING")
        TaskStateMachine.validate_task_transition("PLANNING", "READY")
        TaskStateMachine.validate_task_transition("READY", "RUNNING")
        TaskStateMachine.validate_task_transition("RUNNING", "COMPLETED")
        TaskStateMachine.validate_task_transition("RUNNING", "FAILED")
        TaskStateMachine.validate_task_transition("RUNNING", "WAITING_APPROVAL")
        TaskStateMachine.validate_task_transition("RUNNING", "PAUSED")
        TaskStateMachine.validate_task_transition("WAITING_APPROVAL", "RUNNING")
        TaskStateMachine.validate_task_transition("PAUSED", "RUNNING")
        TaskStateMachine.validate_task_transition("PENDING", "CANCELLED")

    def test_invalid_task_transition_from_completed(self):
        with pytest.raises(InvalidTransitionError):
            TaskStateMachine.validate_task_transition("COMPLETED", "RUNNING")

    def test_invalid_task_transition_from_failed(self):
        with pytest.raises(InvalidTransitionError):
            TaskStateMachine.validate_task_transition("FAILED", "RUNNING")

    def test_invalid_task_transition_backwards(self):
        with pytest.raises(InvalidTransitionError):
            TaskStateMachine.validate_task_transition("RUNNING", "PENDING")

    def test_valid_step_transitions(self):
        TaskStateMachine.validate_step_transition("PENDING", "READY")
        TaskStateMachine.validate_step_transition("READY", "RUNNING")
        TaskStateMachine.validate_step_transition("RUNNING", "COMPLETED")
        TaskStateMachine.validate_step_transition("RUNNING", "FAILED")
        TaskStateMachine.validate_step_transition("FAILED", "READY")  # Retry path

    def test_invalid_step_transition(self):
        with pytest.raises(InvalidTransitionError):
            TaskStateMachine.validate_step_transition("COMPLETED", "RUNNING")

    def test_terminal_states(self):
        assert TaskStateMachine.is_task_terminal("COMPLETED")
        assert TaskStateMachine.is_task_terminal("FAILED")
        assert TaskStateMachine.is_task_terminal("CANCELLED")
        assert not TaskStateMachine.is_task_terminal("RUNNING")
        assert TaskStateMachine.is_step_terminal("COMPLETED")
        assert TaskStateMachine.is_step_terminal("SKIPPED")
        assert not TaskStateMachine.is_step_terminal("RUNNING")
