from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session


class ToolPermission(str, Enum):
    """Permission classification governing tool execution privileges."""
    READ_ONLY = "READ_ONLY"
    COMPUTATION = "COMPUTATION"
    ACTION = "ACTION"


class ToolRiskLevel(str, Enum):
    """Operational risk level for tool invocations."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ToolError(Exception):
    """Base exception for all tool system errors."""
    pass


class ToolValidationError(ToolError):
    """Raised when tool input arguments fail schema validation."""
    pass


class ToolPermissionError(ToolError):
    """Raised when an execution context lacks necessary permission."""
    pass


class ToolExecutionError(ToolError):
    """Raised when a tool encounters an unhandled runtime error."""
    pass


class ToolTimeoutError(ToolError):
    """Raised when a tool exceeds execution time limit."""
    pass


@dataclass
class ToolExecutionContext:
    """Carries environmental context and database session for a tool execution."""
    employee_id: str
    conversation_id: str
    db_session: Optional[Session] = None
    user_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class ToolDefinition(BaseModel):
    """Standardized metadata and parameter contract for a tool."""
    name: str = Field(..., description="Unique tool identifier")
    description: str = Field(..., description="Clear explanation of tool utility for LLM reasoning")
    permission: ToolPermission = Field(default=ToolPermission.READ_ONLY, description="Required permission classification")
    risk_level: ToolRiskLevel = Field(default=ToolRiskLevel.LOW, description="Operational risk level")
    parameters_schema: Dict[str, Any] = Field(default_factory=dict, description="JSON Schema for input parameters")
    enabled: bool = Field(default=True, description="Whether tool is currently active")

    def to_openai_format(self) -> Dict[str, Any]:
        """Formats the tool contract into OpenAI-compatible tool/function definition."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters_schema,
            },
        }


@dataclass
class ToolExecutionResult:
    """Captures outcome, timing, and output of a tool invocation."""
    tool_name: str
    call_id: Optional[str] = None
    status: str = "success"  # success, error, permission_denied
    output: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    duration_ms: float = 0.0


class BaseTool(ABC):
    """Abstract base class for all ATLAS tool implementations."""

    @property
    @abstractmethod
    def definition(self) -> ToolDefinition:
        """Returns the static tool definition and parameter schema."""
        pass

    @abstractmethod
    def execute(self, arguments: Dict[str, Any], context: ToolExecutionContext) -> Dict[str, Any]:
        """Executes the tool logic with strongly validated arguments and context."""
        pass

    def validate_arguments(self, arguments: Dict[str, Any]) -> None:
        """Validates provided arguments against the tool's parameter schema."""
        schema = self.definition.parameters_schema
        required_fields = schema.get("required", [])
        for req in required_fields:
            if req not in arguments:
                raise ToolValidationError(f"Missing required argument '{req}' for tool '{self.definition.name}'.")
