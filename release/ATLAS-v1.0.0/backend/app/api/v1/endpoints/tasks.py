"""Task, workflow, and approval REST API endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.gateway.gateway import AIGateway
from app.core.config import settings
from app.schemas.task import (
    TaskCreate,
    TaskResponse,
    TaskListResponse,
    TaskProgressResponse,
    TaskStepResponse,
    TaskStepListResponse,
    ApprovalResponse,
    ApprovalDecisionRequest,
    ApprovalListResponse,
    TaskPlanResponse,
    TaskPlanStepResponse,
)
from app.services.task_service import task_service
from app.workflow.state_machine import InvalidTransitionError

router = APIRouter()


def _get_ai_gateway() -> AIGateway:
    """Constructs a fresh AI Gateway from settings."""
    return AIGateway(
        provider=settings.AI_PROVIDER,
        api_key=settings.AI_API_KEY or "",
        model=settings.AI_MODEL,
        api_base=settings.AI_API_BASE,
        timeout=settings.AI_TIMEOUT_SECONDS,
    )


# ──────────────────────────────────────────────────────────────
# Task CRUD
# ──────────────────────────────────────────────────────────────

@router.post("/tasks", response_model=TaskResponse, status_code=201)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    """Create a new task for an AI Employee."""
    try:
        task = task_service.create_task(
            db=db,
            employee_id=payload.employee_id,
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            conversation_id=payload.conversation_id,
        )
        return TaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/tasks", response_model=TaskListResponse)
def list_tasks(
    employee_id: str = None,
    status: str = None,
    db: Session = Depends(get_db),
):
    """List tasks with optional filters."""
    tasks = task_service.list_tasks(db, employee_id=employee_id, status=status)
    return TaskListResponse(
        tasks=[TaskResponse.model_validate(t) for t in tasks],
        total=len(tasks),
    )


@router.get("/tasks/{task_id}", response_model=TaskResponse)
def get_task(task_id: str, db: Session = Depends(get_db)):
    """Get a single task by ID."""
    task = task_service.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    return TaskResponse.model_validate(task)


# ──────────────────────────────────────────────────────────────
# Planning & Execution
# ──────────────────────────────────────────────────────────────

@router.post("/tasks/{task_id}/plan", response_model=TaskPlanResponse)
def plan_task(task_id: str, db: Session = Depends(get_db)):
    """Generate and validate a plan for a task."""
    try:
        task, plan, validation = task_service.plan_task(db, task_id)
        return TaskPlanResponse(
            task_id=task.id,
            plan_title=plan.title,
            plan_description=plan.description,
            steps=[
                TaskPlanStepResponse(
                    sequence=s.sequence,
                    title=s.title,
                    description=s.description,
                    step_type=s.step_type,
                    tool_name=s.tool_name,
                    requires_approval=s.requires_approval,
                    risk_level=s.risk_level,
                )
                for s in plan.steps
            ],
            validation_valid=validation.valid,
            validation_errors=validation.errors,
            validation_warnings=validation.warnings,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidTransitionError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/tasks/{task_id}/execute", response_model=TaskResponse)
def execute_task(task_id: str, db: Session = Depends(get_db)):
    """Execute a task workflow."""
    try:
        gateway = _get_ai_gateway()
        task = task_service.execute_task(db, task_id, gateway)
        return TaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidTransitionError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/tasks/{task_id}/pause", response_model=TaskResponse)
def pause_task(task_id: str, db: Session = Depends(get_db)):
    """Pause a running task."""
    try:
        task = task_service.pause_task(db, task_id)
        return TaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidTransitionError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/tasks/{task_id}/resume", response_model=TaskResponse)
def resume_task(task_id: str, db: Session = Depends(get_db)):
    """Resume a paused task."""
    try:
        gateway = _get_ai_gateway()
        task = task_service.resume_task(db, task_id, gateway)
        return TaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidTransitionError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/tasks/{task_id}/cancel", response_model=TaskResponse)
def cancel_task(task_id: str, db: Session = Depends(get_db)):
    """Cancel a task and all its pending steps."""
    try:
        task = task_service.cancel_task(db, task_id)
        return TaskResponse.model_validate(task)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except InvalidTransitionError as e:
        raise HTTPException(status_code=409, detail=str(e))


# ──────────────────────────────────────────────────────────────
# Steps
# ──────────────────────────────────────────────────────────────

@router.get("/tasks/{task_id}/steps", response_model=TaskStepListResponse)
def list_steps(task_id: str, db: Session = Depends(get_db)):
    """List all steps for a task."""
    task = task_service.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    steps = task_service.get_steps(db, task_id)
    return TaskStepListResponse(
        steps=[TaskStepResponse.model_validate(s) for s in steps],
        total=len(steps),
    )


@router.get("/tasks/{task_id}/progress", response_model=TaskProgressResponse)
def get_task_progress(task_id: str, db: Session = Depends(get_db)):
    """Get task progress summary."""
    task = task_service.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    progress = task_service.get_task_progress(task)
    return TaskProgressResponse(**progress)


# ──────────────────────────────────────────────────────────────
# Approvals
# ──────────────────────────────────────────────────────────────

@router.post("/tasks/{task_id}/steps/{step_id}/approve", response_model=ApprovalResponse)
def approve_step(
    task_id: str,
    step_id: str,
    payload: ApprovalDecisionRequest = None,
    db: Session = Depends(get_db),
):
    """Approve a step waiting for human approval."""
    try:
        reason = payload.reason if payload else None
        approval = task_service.approve_step(db, task_id, step_id, reason=reason)
        return ApprovalResponse.model_validate(approval)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/tasks/{task_id}/steps/{step_id}/reject", response_model=ApprovalResponse)
def reject_step(
    task_id: str,
    step_id: str,
    payload: ApprovalDecisionRequest = None,
    db: Session = Depends(get_db),
):
    """Reject a step waiting for human approval."""
    try:
        reason = payload.reason if payload else None
        approval = task_service.reject_step(db, task_id, step_id, reason=reason)
        return ApprovalResponse.model_validate(approval)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/tasks/{task_id}/approvals", response_model=ApprovalListResponse)
def list_approvals(task_id: str, db: Session = Depends(get_db)):
    """List all approvals for a task."""
    task = task_service.get_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail=f"Task '{task_id}' not found.")
    approvals = task_service.get_approvals(db, task_id)
    return ApprovalListResponse(
        approvals=[ApprovalResponse.model_validate(a) for a in approvals],
        total=len(approvals),
    )
