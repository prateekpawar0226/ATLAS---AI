from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field
from app.tools.base import ToolPermission, ToolRiskLevel


class ToolDefinitionResponse(BaseModel):
    """Schema exposing tool metadata and parameters for inspection."""
    model_config = ConfigDict(from_attributes=True)

    name: str
    description: str
    permission: ToolPermission
    risk_level: ToolRiskLevel
    parameters_schema: Dict[str, Any]
    enabled: bool


class ToolListResponse(BaseModel):
    """List of registered and available tools."""
    tools: List[ToolDefinitionResponse]
    total_tools: int


class ToolExecutionResponse(BaseModel):
    """Summary of a tool execution returned in conversation messages."""
    model_config = ConfigDict(from_attributes=True)

    id: Optional[str] = None
    tool_name: str
    status: str  # success, error, permission_denied
    input_metadata: Dict[str, Any] = Field(default_factory=dict)
    output_metadata: Dict[str, Any] = Field(default_factory=dict)
    error_message: Optional[str] = None
    duration_ms: float = 0.0


class ToolExecutionAuditResponse(BaseModel):
    """Detailed audit log item for tool execution."""
    model_config = ConfigDict(from_attributes=True)

    id: str
    employee_id: str
    conversation_id: str
    tool_name: str
    status: str
    input_metadata: Dict[str, Any]
    output_metadata: Dict[str, Any]
    error_message: Optional[str]
    duration_ms: float
    created_at: datetime


class ToolExecutionAuditListResponse(BaseModel):
    """Paginated list of tool execution audit records."""
    items: List[ToolExecutionAuditResponse]
    total: int
