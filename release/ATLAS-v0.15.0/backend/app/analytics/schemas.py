"""Pydantic schemas for Organizational Intelligence, Analytics APIs, and Insight endpoints."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, ConfigDict


class TimeWindowQuery(BaseModel):
    window: Optional[str] = Field(None, description="today, last_7_days, last_30_days, last_90_days, or custom")
    start_date: Optional[datetime] = Field(None, description="Start date for custom range (UTC)")
    end_date: Optional[datetime] = Field(None, description="End date for custom range (UTC)")


class ExecutiveOverviewResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    total_ai_employees: int
    active_ai_employees: int
    archived_ai_employees: int
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    running_tasks: int
    task_backlog: int
    task_completion_rate: float
    automation_rate: float
    operational_reliability_score: float
    total_conversations: int
    total_messages: int
    total_tool_executions: int
    total_connector_executions: int
    total_guardrail_events: int
    pending_reviews: int
    active_insights_count: int


class TaskAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    cancelled_tasks: int
    running_tasks: int
    pending_tasks: int
    waiting_approval_tasks: int
    completion_rate: float
    failure_rate: float
    cancellation_rate: float
    approval_rate: float
    retry_rate: float
    recovery_rate: float
    backlog: int
    throughput_per_day: float
    avg_completion_time_seconds: Optional[float]
    median_completion_time_seconds: Optional[float]
    p95_completion_time_seconds: Optional[float]


class EmployeePerformanceItem(BaseModel):
    employee_id: str
    name: str
    role: str
    status: str
    total_tasks: int
    completed_tasks: int
    failed_tasks: int
    completion_rate: float
    failure_rate: float
    avg_duration_seconds: Optional[float]
    tool_executions: int
    tool_success_rate: float
    guardrail_events: int
    message_count: int
    effectiveness_score: float


class EmployeeAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    employees: List[EmployeePerformanceItem]
    total_count: int


class WorkflowAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    total_steps: int
    completed_steps: int
    failed_steps: int
    step_success_rate: float
    step_retry_rate: float
    avg_step_duration_seconds: Optional[float]
    median_step_duration_seconds: Optional[float]
    p95_step_duration_seconds: Optional[float]
    frequently_failing_steps: Dict[str, Any]


class ToolAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    total_invocations: int
    successful_calls: int
    failed_calls: int
    denied_calls: int
    success_rate: float
    avg_latency_ms: Optional[float]
    median_latency_ms: Optional[float]
    p95_latency_ms: Optional[float]
    by_tool: Dict[str, Any]


class ConnectorAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    total_operations: int
    successful_operations: int
    failures: int
    rate_limit_events: int
    timeout_events: int
    auth_failures: int
    success_rate: float
    avg_latency_ms: Optional[float]
    median_latency_ms: Optional[float]
    p95_latency_ms: Optional[float]
    active_connections: int
    by_type: Dict[str, Any]
    by_capability: Dict[str, int]


class SafetyAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    total_events: int
    blocks: int
    redactions: int
    reviews_flagged: int
    prompt_injections: int
    secret_leaks: int
    grounding_failures: int
    tool_blocks: int
    memory_violations: int
    workflow_violations: int
    guardrail_block_rate: float
    by_category: Dict[str, int]
    by_stage: Dict[str, int]


class MemoryAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    created: int
    updated: int
    deleted: int
    expired: int
    retrieved: int
    total_active_memories: int


class ReviewAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    total_reviews: int
    approved: int
    rejected: int
    pending: int
    expired: int
    approval_rate: float
    rejection_rate: float
    review_backlog: int
    avg_review_duration_seconds: Optional[float]


class ReliabilityAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    operational_reliability_score: float
    ai_reliability_rate: float
    workflow_reliability_rate: float
    tool_reliability_rate: float
    connector_reliability_rate: float
    safety_reliability_rate: float
    avg_ai_latency_ms: Optional[float]
    median_ai_latency_ms: Optional[float]
    p95_ai_latency_ms: Optional[float]
    ai_error_categories: Dict[str, int]


class UsageAnalyticsResponse(BaseModel):
    time_window: str
    start_date: datetime
    end_date: datetime
    total_interactions: int
    estimated_input_tokens: int
    estimated_output_tokens: int
    estimated_total_tokens: int
    total_tool_executions: int
    total_connector_operations: int
    estimation_notice: str = "ESTIMATED: Token usage calculated via deterministic character approximation."


class TrendsAnalyticsResponse(BaseModel):
    current_window: str
    start_date: datetime
    end_date: datetime
    previous_start_date: datetime
    previous_end_date: datetime
    trends: Dict[str, Dict[str, Any]]


class InsightItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    type: str
    severity: str
    title: str
    description: str
    evidence: Dict[str, Any]
    status: str
    affected_entity_type: Optional[str] = None
    affected_entity_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class InsightListResponse(BaseModel):
    items: List[InsightItemResponse]
    total: int


class InsightStatusUpdatePayload(BaseModel):
    status: str = Field(..., description="ACTIVE, ACKNOWLEDGED, or DISMISSED")
