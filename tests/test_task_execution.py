"""Tests for Phase 7 task execution, completion, cancellation, pause/resume."""

import pytest
from app.models.task import Task, TaskStep, Approval
from app.services.task_service import task_service
from app.workflow.state_machine import InvalidTransitionError


class TestTaskCreation:
    """Task creation via TaskService."""

    def test_create_task_for_active_employee(self, db_session, sample_employee):
        task = task_service.create_task(
            db=db_session,
            employee_id=sample_employee.id,
            title="Execution Test Task",
            description="Calculate totals",
            priority="MEDIUM",
        )
        assert task.id is not None
        assert task.status == "PENDING"
        assert task.employee_id == sample_employee.id

    def test_create_task_for_nonexistent_employee(self, db_session):
        with pytest.raises(ValueError, match="does not exist"):
            task_service.create_task(db=db_session, employee_id="fake-id", title="Test")

    def test_create_task_invalid_priority(self, db_session, sample_employee):
        with pytest.raises(ValueError, match="Invalid priority"):
            task_service.create_task(
                db=db_session,
                employee_id=sample_employee.id,
                title="Test",
                priority="ULTRA",
            )


class TestTaskPlanning:
    """Task planning via TaskService."""

    def test_plan_task_produces_steps(self, db_session, sample_employee):
        task = task_service.create_task(
            db=db_session,
            employee_id=sample_employee.id,
            title="Planning Test",
            description="Search knowledge about vacation policy",
        )
        task, plan, validation = task_service.plan_task(db_session, task.id)
        assert task.status == "READY"
        assert task.total_steps > 0
        assert validation.valid
        assert len(plan.steps) > 0

    def test_plan_task_not_pending(self, db_session, sample_employee):
        task = task_service.create_task(
            db=db_session,
            employee_id=sample_employee.id,
            title="Already Planned",
        )
        task_service.plan_task(db_session, task.id)  # Plan once
        with pytest.raises(ValueError, match="PENDING"):
            task_service.plan_task(db_session, task.id)  # Plan again should fail


class TestTaskCancellation:
    """Task cancellation via TaskService."""

    def test_cancel_pending_task(self, db_session, sample_employee):
        task = task_service.create_task(
            db=db_session,
            employee_id=sample_employee.id,
            title="Cancel Test",
        )
        cancelled = task_service.cancel_task(db_session, task.id)
        assert cancelled.status == "CANCELLED"
        assert cancelled.cancelled_at is not None

    def test_cancel_ready_task(self, db_session, sample_employee):
        task = task_service.create_task(
            db=db_session,
            employee_id=sample_employee.id,
            title="Cancel Ready",
            description="Calculate something",
        )
        task_service.plan_task(db_session, task.id)
        cancelled = task_service.cancel_task(db_session, task.id)
        assert cancelled.status == "CANCELLED"
        # All steps should be cancelled
        steps = task_service.get_steps(db_session, task.id)
        for step in steps:
            assert step.status == "CANCELLED"

    def test_cannot_cancel_completed_task(self, db_session, sample_employee):
        task = task_service.create_task(
            db=db_session,
            employee_id=sample_employee.id,
            title="Complete Then Cancel",
            description="Hello",
        )
        task_service.plan_task(db_session, task.id)
        # Manually set to completed
        task.status = "RUNNING"
        db_session.commit()
        task.status = "COMPLETED"
        db_session.commit()
        with pytest.raises(InvalidTransitionError):
            task_service.cancel_task(db_session, task.id)


class TestTaskProgress:
    """Task progress calculation."""

    def test_progress_zero_for_new_task(self, db_session, sample_employee):
        task = task_service.create_task(
            db=db_session,
            employee_id=sample_employee.id,
            title="Progress Test",
            description="Calculate and search knowledge",
        )
        task_service.plan_task(db_session, task.id)
        progress = task_service.get_task_progress(task)
        assert progress["progress_percent"] == 0.0
        assert progress["total_steps"] > 0
        assert progress["completed_steps"] == 0


class TestTaskListing:
    """Task listing and filtering."""

    def test_list_tasks_for_employee(self, db_session, sample_employee):
        task_service.create_task(db=db_session, employee_id=sample_employee.id, title="List Test 1")
        task_service.create_task(db=db_session, employee_id=sample_employee.id, title="List Test 2")
        tasks = task_service.list_tasks(db_session, employee_id=sample_employee.id)
        assert len(tasks) >= 2

    def test_list_tasks_by_status(self, db_session, sample_employee):
        task = task_service.create_task(
            db=db_session,
            employee_id=sample_employee.id,
            title="Status Filter Test",
        )
        pending_tasks = task_service.list_tasks(db_session, status="PENDING")
        assert any(t.id == task.id for t in pending_tasks)

    def test_get_nonexistent_task(self, db_session):
        result = task_service.get_task(db_session, "nonexistent-id")
        assert result is None
