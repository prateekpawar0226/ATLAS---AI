"""Tests for Phase 7 approval workflow."""

import pytest
from datetime import datetime, timezone, timedelta
from app.models.task import Task, TaskStep, Approval
from app.services.task_service import task_service


class TestApprovalCreation:
    """Approval creation and retrieval."""

    def test_approval_created_for_step(self, db_session, sample_employee):
        task = Task(
            employee_id=sample_employee.id,
            title="Approval Creation Test",
            status="RUNNING",
        )
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id,
            sequence=1,
            title="Approval Step",
            step_type="TOOL_EXECUTION",
            status="WAITING_APPROVAL",
            requires_approval=True,
            risk_level="HIGH",
        )
        db_session.add(step)
        db_session.commit()

        approval = Approval(
            task_id=task.id,
            step_id=step.id,
            decision="PENDING",
            action_summary="Execute high-risk operation",
            risk_level="HIGH",
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        )
        db_session.add(approval)
        db_session.commit()
        db_session.refresh(approval)

        assert approval.decision == "PENDING"
        assert approval.expires_at is not None

    def test_list_approvals_for_task(self, db_session, sample_employee):
        task = Task(
            employee_id=sample_employee.id,
            title="Approval List Test",
            status="RUNNING",
        )
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id, sequence=1, title="S1",
            step_type="VERIFICATION", status="WAITING_APPROVAL",
            requires_approval=True,
        )
        db_session.add(step)
        db_session.commit()

        approval = Approval(task_id=task.id, step_id=step.id, decision="PENDING")
        db_session.add(approval)
        db_session.commit()

        approvals = task_service.get_approvals(db_session, task.id)
        assert len(approvals) >= 1


class TestApprovalDecisions:
    """Approval approve and reject operations."""

    def test_approve_step(self, db_session, sample_employee):
        task = Task(
            employee_id=sample_employee.id,
            title="Approve Test",
            status="RUNNING",
        )
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id, sequence=1, title="Approve Step",
            step_type="TOOL_EXECUTION", status="WAITING_APPROVAL",
            requires_approval=True,
        )
        db_session.add(step)
        db_session.commit()

        approval = Approval(
            task_id=task.id, step_id=step.id,
            decision="PENDING",
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        )
        db_session.add(approval)
        db_session.commit()

        result = task_service.approve_step(db_session, task.id, step.id, reason="Looks good")
        assert result.decision == "APPROVED"
        assert result.decided_at is not None
        assert result.decision_reason == "Looks good"

    def test_reject_step(self, db_session, sample_employee):
        task = Task(
            employee_id=sample_employee.id,
            title="Reject Test",
            status="RUNNING",
        )
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id, sequence=1, title="Reject Step",
            step_type="TOOL_EXECUTION", status="WAITING_APPROVAL",
            requires_approval=True,
        )
        db_session.add(step)
        db_session.commit()

        approval = Approval(
            task_id=task.id, step_id=step.id,
            decision="PENDING",
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        )
        db_session.add(approval)
        db_session.commit()

        result = task_service.reject_step(db_session, task.id, step.id, reason="Too risky")
        assert result.decision == "REJECTED"
        assert result.decision_reason == "Too risky"

    def test_approve_non_waiting_step_fails(self, db_session, sample_employee):
        task = Task(
            employee_id=sample_employee.id,
            title="Non-Waiting Approve",
            status="RUNNING",
        )
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id, sequence=1, title="Not Waiting",
            step_type="VERIFICATION", status="PENDING",
        )
        db_session.add(step)
        db_session.commit()

        with pytest.raises(ValueError, match="not WAITING_APPROVAL"):
            task_service.approve_step(db_session, task.id, step.id)

    def test_approve_wrong_task_fails(self, db_session, sample_employee):
        with pytest.raises(ValueError, match="not found"):
            task_service.approve_step(db_session, "fake-task", "fake-step")

    def test_approve_expired_approval_fails(self, db_session, sample_employee):
        task = Task(
            employee_id=sample_employee.id,
            title="Expired Approve",
            status="RUNNING",
        )
        db_session.add(task)
        db_session.commit()

        step = TaskStep(
            task_id=task.id, sequence=1, title="Expired Step",
            step_type="TOOL_EXECUTION", status="WAITING_APPROVAL",
            requires_approval=True,
        )
        db_session.add(step)
        db_session.commit()

        # Create expired approval
        approval = Approval(
            task_id=task.id, step_id=step.id,
            decision="PENDING",
            expires_at=datetime.now(timezone.utc) - timedelta(hours=1),  # Already expired
        )
        db_session.add(approval)
        db_session.commit()

        with pytest.raises(ValueError, match="expired"):
            task_service.approve_step(db_session, task.id, step.id)
