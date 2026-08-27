"""Task service orchestrating the full task lifecycle."""

import uuid
from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.logging import logger
from app.gateway.gateway import AIGateway
from app.models.employee import Employee
from app.models.task import Task, TaskStep, Approval
from app.tools.registry import tool_registry
from app.workflow.executor import WorkflowExecutor
from app.workflow.planner import DeterministicPlanner, TaskPlan
from app.workflow.state_machine import TaskStateMachine, InvalidTransitionError
from app.workflow.validator import PlanValidator, PlanValidationResult


class TaskService:
    """Orchestrates task creation, planning, execution, approval, and lifecycle management."""

    def __init__(self):
        self.planner = DeterministicPlanner()
        self.executor = WorkflowExecutor()

    # ──────────────────────────────────────────────────────────
    # Task CRUD
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def create_task(
        db: Session,
        employee_id: str,
        title: str,
        description: Optional[str] = None,
        priority: str = "MEDIUM",
        conversation_id: Optional[str] = None,
        organization_id: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> Task:
        """Creates a new task for an active employee, scoped to an organization."""
        query = db.query(Employee).filter(Employee.id == employee_id)
        if organization_id:
            query = query.filter(Employee.organization_id == organization_id)
        employee = query.first()

        if not employee:
            raise ValueError(f"Employee with id '{employee_id}' does not exist.")
        if employee.status != "active":
            raise ValueError(f"Cannot create task for employee '{employee.name}' with status '{employee.status}'.")

        if priority not in ("LOW", "MEDIUM", "HIGH", "CRITICAL"):
            raise ValueError(f"Invalid priority '{priority}'. Must be LOW, MEDIUM, HIGH, or CRITICAL.")

        final_org_id = organization_id or employee.organization_id
        task = Task(
            organization_id=final_org_id,
            created_by_user_id=user_id,
            employee_id=employee_id,
            title=title,
            description=description,
            priority=priority,
            conversation_id=conversation_id,
            status="PENDING",
        )
        db.add(task)
        db.commit()
        db.refresh(task)
        logger.info("Created task %s for employee %s: '%s' (org=%s)", task.id, employee_id, title, final_org_id)
        return task

    @staticmethod
    def get_task(db: Session, task_id: str, organization_id: Optional[str] = None) -> Optional[Task]:
        """Retrieves a task by ID, optionally verifying tenant organization."""
        query = db.query(Task).filter(Task.id == task_id)
        if organization_id:
            query = query.filter(Task.organization_id == organization_id)
        return query.first()

    @staticmethod
    def list_tasks(
        db: Session,
        employee_id: Optional[str] = None,
        status: Optional[str] = None,
        organization_id: Optional[str] = None,
    ) -> List[Task]:
        """Lists tasks with optional employee, status, and organization filters."""
        query = db.query(Task)
        if organization_id:
            query = query.filter(Task.organization_id == organization_id)
        if employee_id:
            query = query.filter(Task.employee_id == employee_id)
        if status:
            query = query.filter(Task.status == status)
        return query.order_by(Task.created_at.desc()).all()

    # ──────────────────────────────────────────────────────────
    # Planning
    # ──────────────────────────────────────────────────────────

    def plan_task(self, db: Session, task_id: str) -> tuple:
        """Generates and validates a plan for a task. Returns (task, plan, validation_result)."""
        task = self.get_task(db, task_id)
        if not task:
            raise ValueError(f"Task with id '{task_id}' does not exist.")

        if task.status != "PENDING":
            raise ValueError(f"Task must be in PENDING status to plan, currently '{task.status}'.")

        employee = task.employee
        if not employee:
            raise ValueError("Associated employee not found.")

        # Transition to PLANNING
        TaskStateMachine.validate_task_transition(task.status, "PLANNING")
        task.status = "PLANNING"
        db.commit()

        # Get available tool names
        available_tools = [t.definition.name for t in tool_registry.list_tools(enabled_only=True)]

        # Generate plan
        request_text = task.description or task.title
        plan = self.planner.generate_plan(
            request=request_text,
            employee_name=employee.name,
            employee_role=employee.role,
            available_tools=available_tools,
        )

        # Validate plan
        validator = PlanValidator(available_tools=available_tools)
        validation_result = validator.validate(plan)

        if not validation_result.valid:
            task.status = "FAILED"
            task.error_category = "plan_validation_failed"
            task.error_message_safe = "; ".join(validation_result.errors[:3])
            db.commit()
            logger.warning("Plan validation failed for task %s: %s", task_id, validation_result.errors)
            return task, plan, validation_result

        # Persist steps
        for planned_step in plan.steps:
            step = TaskStep(
                task_id=task.id,
                sequence=planned_step.sequence,
                title=planned_step.title,
                description=planned_step.description,
                step_type=planned_step.step_type,
                tool_name=planned_step.tool_name,
                requires_approval=planned_step.requires_approval,
                risk_level=planned_step.risk_level,
                input_reference=planned_step.input_reference,
                max_retries=settings.MAX_TASK_RETRIES,
                status="PENDING",
            )
            db.add(step)

        task.total_steps = len(plan.steps)
        task.completed_steps = 0

        # Transition to READY
        TaskStateMachine.validate_task_transition(task.status, "READY")
        task.status = "READY"
        db.commit()
        db.refresh(task)

        logger.info("Task %s planned with %d steps, status READY.", task_id, len(plan.steps))
        return task, plan, validation_result

    # ──────────────────────────────────────────────────────────
    # Execution
    # ──────────────────────────────────────────────────────────

    def execute_task(self, db: Session, task_id: str, ai_gateway: AIGateway) -> Task:
        """Executes a task workflow."""
        task = self.get_task(db, task_id)
        if not task:
            raise ValueError(f"Task with id '{task_id}' does not exist.")

        if task.status not in ("READY", "RUNNING", "WAITING_APPROVAL"):
            raise ValueError(f"Task must be READY, RUNNING, or WAITING_APPROVAL to execute, currently '{task.status}'.")

        return self.executor.execute(db, task, ai_gateway)

    # ──────────────────────────────────────────────────────────
    # Pause / Resume / Cancel
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def pause_task(db: Session, task_id: str) -> Task:
        """Pauses a running task."""
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise ValueError(f"Task with id '{task_id}' does not exist.")

        TaskStateMachine.validate_task_transition(task.status, "PAUSED")
        task.status = "PAUSED"
        db.commit()
        db.refresh(task)
        logger.info("Task %s paused.", task_id)
        return task

    def resume_task(self, db: Session, task_id: str, ai_gateway: AIGateway) -> Task:
        """Resumes a paused task."""
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise ValueError(f"Task with id '{task_id}' does not exist.")

        TaskStateMachine.validate_task_transition(task.status, "RUNNING")
        task.status = "RUNNING"
        db.commit()

        return self.executor.execute(db, task, ai_gateway)

    @staticmethod
    def cancel_task(db: Session, task_id: str) -> Task:
        """Cancels a task and all its pending steps."""
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise ValueError(f"Task with id '{task_id}' does not exist.")

        TaskStateMachine.validate_task_transition(task.status, "CANCELLED")
        task.status = "CANCELLED"
        task.cancelled_at = datetime.now(timezone.utc)

        # Cancel all non-terminal steps
        for step in task.steps:
            if not TaskStateMachine.is_step_terminal(step.status):
                try:
                    TaskStateMachine.validate_step_transition(step.status, "CANCELLED")
                    step.status = "CANCELLED"
                except InvalidTransitionError:
                    pass

        # Cancel pending approvals
        pending_approvals = (
            db.query(Approval)
            .filter(Approval.task_id == task_id, Approval.decision == "PENDING")
            .all()
        )
        for approval in pending_approvals:
            approval.decision = "CANCELLED"
            approval.decided_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(task)
        logger.info("Task %s cancelled.", task_id)
        return task

    # ──────────────────────────────────────────────────────────
    # Approval Management
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def approve_step(
        db: Session,
        task_id: str,
        step_id: str,
        reason: Optional[str] = None,
    ) -> Approval:
        """Approves a step that is waiting for human approval."""
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise ValueError(f"Task '{task_id}' not found.")

        step = db.query(TaskStep).filter(TaskStep.id == step_id, TaskStep.task_id == task_id).first()
        if not step:
            raise ValueError(f"Step '{step_id}' not found in task '{task_id}'.")

        if step.status != "WAITING_APPROVAL":
            raise ValueError(f"Step is in status '{step.status}', not WAITING_APPROVAL.")

        approval = (
            db.query(Approval)
            .filter(Approval.task_id == task_id, Approval.step_id == step_id, Approval.decision == "PENDING")
            .order_by(Approval.requested_at.desc())
            .first()
        )
        if not approval:
            raise ValueError("No pending approval found for this step.")

        # Check expiration
        if approval.expires_at:
            exp = approval.expires_at.replace(tzinfo=timezone.utc) if approval.expires_at.tzinfo is None else approval.expires_at
            if datetime.now(timezone.utc) > exp:
                approval.decision = "EXPIRED"
                approval.decided_at = datetime.now(timezone.utc)
                db.commit()
                raise ValueError("Approval has expired.")

        approval.decision = "APPROVED"
        approval.decided_at = datetime.now(timezone.utc)
        approval.decision_reason = reason
        db.commit()
        db.refresh(approval)
        logger.info("Step %s approved for task %s.", step_id, task_id)
        return approval

    @staticmethod
    def reject_step(
        db: Session,
        task_id: str,
        step_id: str,
        reason: Optional[str] = None,
    ) -> Approval:
        """Rejects a step that is waiting for human approval."""
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise ValueError(f"Task '{task_id}' not found.")

        step = db.query(TaskStep).filter(TaskStep.id == step_id, TaskStep.task_id == task_id).first()
        if not step:
            raise ValueError(f"Step '{step_id}' not found in task '{task_id}'.")

        if step.status != "WAITING_APPROVAL":
            raise ValueError(f"Step is in status '{step.status}', not WAITING_APPROVAL.")

        approval = (
            db.query(Approval)
            .filter(Approval.task_id == task_id, Approval.step_id == step_id, Approval.decision == "PENDING")
            .order_by(Approval.requested_at.desc())
            .first()
        )
        if not approval:
            raise ValueError("No pending approval found for this step.")

        approval.decision = "REJECTED"
        approval.decided_at = datetime.now(timezone.utc)
        approval.decision_reason = reason
        db.commit()
        db.refresh(approval)
        logger.info("Step %s rejected for task %s.", step_id, task_id)
        return approval

    # ──────────────────────────────────────────────────────────
    # Query Helpers
    # ──────────────────────────────────────────────────────────

    @staticmethod
    def get_steps(db: Session, task_id: str) -> List[TaskStep]:
        """Gets all steps for a task, ordered by sequence."""
        return (
            db.query(TaskStep)
            .filter(TaskStep.task_id == task_id)
            .order_by(TaskStep.sequence)
            .all()
        )

    @staticmethod
    def get_approvals(db: Session, task_id: str) -> List[Approval]:
        """Gets all approvals for a task."""
        return (
            db.query(Approval)
            .filter(Approval.task_id == task_id)
            .order_by(Approval.requested_at.desc())
            .all()
        )

    @staticmethod
    def get_task_progress(task: Task) -> dict:
        """Computes task progress metrics."""
        total = task.total_steps
        completed = task.completed_steps
        progress = (completed / total * 100.0) if total > 0 else 0.0

        # Find current active step
        current_step = None
        if task.steps:
            for step in sorted(task.steps, key=lambda s: s.sequence):
                if step.status in ("RUNNING", "WAITING_APPROVAL", "READY"):
                    current_step = step
                    break

        return {
            "task_id": task.id,
            "status": task.status,
            "total_steps": total,
            "completed_steps": completed,
            "progress_percent": round(progress, 1),
            "current_step_sequence": current_step.sequence if current_step else None,
            "current_step_title": current_step.title if current_step else None,
        }


task_service = TaskService()
