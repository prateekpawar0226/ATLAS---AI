from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict


class LatencyPercentiles(BaseModel):
    count: int
    avg_ms: float
    min_ms: float
    max_ms: float
    p50_ms: float
    p95_ms: float
    sample_size_label: str


class ObservabilitySummaryResponse(BaseModel):
    total_requests: int
    successful_requests: int
    failed_requests: int
    error_rate: float
    p50_latency_ms: float
    p95_latency_ms: float
    avg_latency_ms: float
    sample_size_label: str


class LatencyMetricsResponse(BaseModel):
    overall: LatencyPercentiles
    retrieval: LatencyPercentiles
    model: LatencyPercentiles
    tool: LatencyPercentiles


class ErrorMetricsResponse(BaseModel):
    total_errors: int
    categories: Dict[str, int]


class ToolBreakdownItem(BaseModel):
    count: int
    success: int
    failed: int
    total_ms: float
    avg_duration_ms: float
    success_rate: float


class ToolObservabilityResponse(BaseModel):
    total_tool_executions: int
    tool_success_rate: float
    avg_tool_latency_ms: float
    tools_breakdown: Dict[str, ToolBreakdownItem]


class RetrievalObservabilityResponse(BaseModel):
    total_retrieval_queries: int
    retrieval_latency: LatencyPercentiles
