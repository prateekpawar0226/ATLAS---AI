"""Pydantic schemas for task, step, and approval API operations."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict


# ──────────────────────────────────────────────────────────────
# Task Schemas
# ──────────────────────────────────────────────────────────────

class TaskCreate(BaseModel):
    """Schema for creating a new task."""
    employee_id: str = Field(..., description="ID of the AI Employee to assign the task to")
    title: str = Field(..., max_length=255, description="Task title")
    description: Optional[str] = Field(default=None, description="Detailed task description / user request")
    priority: str = Field(default="MEDIUM", description="Priority: LOW, MEDIUM, HIGH, CRITICAL")
    conversation_id: Optional[str] = Field(default=None, description="Optional linked conversation ID")


class TaskResponse(BaseModel):
    """Response schema for a single task."""
    id: str
    employee_id: str
    conversation_id: Optional[str] = None
    title: str
    description: Optional[str] = None
    status: str
    priority: str
    total_steps: int
    completed_steps: int
    error_category: Optional[str] = None
    error_message_safe: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class TaskListResponse(BaseModel):
    """Response schema for listing tasks."""
    tasks: List[TaskResponse] = Field(default_factory=list)
    total: int = 0


class TaskProgressResponse(BaseModel):
    """Task progress summary."""
    task_id: str
    status: str
    total_steps: int
    completed_steps: int
    progress_percent: float
    current_step_sequence: Optional[int] = None
    current_step_title: Optional[str] = None


# ──────────────────────────────────────────────────────────────
# Step Schemas
# ──────────────────────────────────────────────────────────────

class TaskStepResponse(BaseModel):
    """Response schema for a single task step."""
    id: str
    task_id: str
    sequence: int
    title: str
    description: Optional[str] = None
    step_type: str
    status: str
    tool_name: Optional[str] = None
    requires_approval: bool
    risk_level: str
    retry_count: int
    max_retries: int
    input_reference: Optional[Dict[str, Any]] = None
    output_reference: Optional[Dict[str, Any]] = None
    error_category: Optional[str] = None
    error_message_safe: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TaskStepListResponse(BaseModel):
    """Response schema for listing task steps."""
    steps: List[TaskStepResponse] = Field(default_factory=list)
    total: int = 0


# ──────────────────────────────────────────────────────────────
# Approval Schemas
# ──────────────────────────────────────────────────────────────

class ApprovalResponse(BaseModel):
    """Response schema for an approval record."""
    id: str
    task_id: str
    step_id: str
    requested_at: datetime
    requested_by: Optional[str] = None
    decision: str
    decided_at: Optional[datetime] = None
    decision_reason: Optional[str] = None
    expires_at: Optional[datetime] = None
    action_summary: Optional[str] = None
    risk_level: Optional[str] = None
    tool_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ApprovalDecisionRequest(BaseModel):
    """Schema for submitting an approval decision."""
    reason: Optional[str] = Field(default=None, max_length=500, description="Reason for the decision")


class ApprovalListResponse(BaseModel):
    """Response schema for listing approvals."""
    approvals: List[ApprovalResponse] = Field(default_factory=list)
    total: int = 0


# ──────────────────────────────────────────────────────────────
# Plan Schemas
# ──────────────────────────────────────────────────────────────

class TaskPlanStepResponse(BaseModel):
    """Response for a single planned step."""
    sequence: int
    title: str
    description: str = ""
    step_type: str
    tool_name: Optional[str] = None
    requires_approval: bool = False
    risk_level: str = "LOW"


class TaskPlanResponse(BaseModel):
    """Response showing the generated plan for a task."""
    task_id: str
    plan_title: str
    plan_description: str = ""
    steps: List[TaskPlanStepResponse] = Field(default_factory=list)
    validation_valid: bool = True
    validation_errors: List[str] = Field(default_factory=list)
    validation_warnings: List[str] = Field(default_factory=list)
