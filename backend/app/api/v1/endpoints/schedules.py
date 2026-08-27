"""Autonomous Schedules REST API Endpoints."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.auth.context import OrganizationContext
from app.auth.dependencies import get_current_org_context
from app.workflow.scheduler import (
    get_autonomous_scheduler,
    AutonomousTaskScheduler,
    ScheduleFrequency,
    ScheduledTaskEntry,
)

router = APIRouter()


class CreateScheduleRequest(BaseModel):
    title: str = Field(..., min_length=3)
    assigned_employee_id: str
    assigned_employee_name: str
    frequency: ScheduleFrequency
    cron_expression: str = Field(default="0 9 * * *")
    prompt_payload: str = Field(..., min_length=5)


@router.get("", response_model=List[Dict[str, Any]])
def list_schedules(
    context: OrganizationContext = Depends(get_current_org_context),
    scheduler: AutonomousTaskScheduler = Depends(get_autonomous_scheduler),
):
    """Lists all configured autonomous task schedules."""
    schedules = scheduler.list_schedules(organization_id=context.organization_id)
    return [
        {
            "id": s.id,
            "organization_id": s.organization_id,
            "title": s.title,
            "assigned_employee_id": s.assigned_employee_id,
            "assigned_employee_name": s.assigned_employee_name,
            "frequency": s.frequency.value,
            "cron_expression": s.cron_expression,
            "status": s.status.value,
            "prompt_payload": s.prompt_payload,
            "last_run_at": s.last_run_at,
            "next_run_at": s.next_run_at,
            "run_count": s.run_count,
            "created_at": s.created_at,
        }
        for s in schedules
    ]


@router.post("", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def create_schedule(
    payload: CreateScheduleRequest,
    context: OrganizationContext = Depends(get_current_org_context),
    scheduler: AutonomousTaskScheduler = Depends(get_autonomous_scheduler),
):
    """Creates a new recurring autonomous schedule."""
    entry = scheduler.create_schedule(
        organization_id=context.organization_id,
        title=payload.title,
        assigned_employee_id=payload.assigned_employee_id,
        assigned_employee_name=payload.assigned_employee_name,
        frequency=payload.frequency,
        cron_expression=payload.cron_expression,
        prompt_payload=payload.prompt_payload,
    )
    return {
        "id": entry.id,
        "organization_id": entry.organization_id,
        "title": entry.title,
        "assigned_employee_id": entry.assigned_employee_id,
        "assigned_employee_name": entry.assigned_employee_name,
        "frequency": entry.frequency.value,
        "cron_expression": entry.cron_expression,
        "status": entry.status.value,
        "prompt_payload": entry.prompt_payload,
        "last_run_at": entry.last_run_at,
        "next_run_at": entry.next_run_at,
        "run_count": entry.run_count,
        "created_at": entry.created_at,
    }


@router.post("/{schedule_id}/trigger", response_model=Dict[str, Any])
def trigger_schedule_now(
    schedule_id: str,
    context: OrganizationContext = Depends(get_current_org_context),
    scheduler: AutonomousTaskScheduler = Depends(get_autonomous_scheduler),
):
    """Manually triggers immediate execution of a scheduled task."""
    entry = scheduler.trigger_schedule(schedule_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found")
    return {
        "id": entry.id,
        "status": "TRIGGERED",
        "last_run_at": entry.last_run_at,
        "run_count": entry.run_count,
        "message": f"Successfully triggered execution for '{entry.title}'.",
    }


@router.patch("/{schedule_id}/toggle", response_model=Dict[str, Any])
def toggle_schedule_status(
    schedule_id: str,
    context: OrganizationContext = Depends(get_current_org_context),
    scheduler: AutonomousTaskScheduler = Depends(get_autonomous_scheduler),
):
    """Toggles active/paused status of a scheduled task."""
    entry = scheduler.toggle_schedule(schedule_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Schedule not found")
    return {
        "id": entry.id,
        "status": entry.status.value,
        "message": f"Schedule '{entry.title}' status updated to {entry.status.value}.",
    }
