from datetime import datetime
from typing import Literal, List
from pydantic import BaseModel, Field, ConfigDict, field_validator
from app.schemas.knowledge import SourceAttribution
from app.schemas.tool import ToolExecutionResponse


class MessageCreate(BaseModel):
    content: str = Field(..., min_length=1, description="Message text content")

    @field_validator("content")
    @classmethod
    def validate_non_empty(cls, v: str) -> str:
        trimmed = v.strip()
        if not trimmed:
            raise ValueError("Message content cannot be empty or only whitespace")
        return trimmed


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    conversation_id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


class SendMessageResponse(BaseModel):
    user_message: MessageResponse
    assistant_message: MessageResponse
    sources: List[SourceAttribution] = Field(default_factory=list)
    tool_executions: List[ToolExecutionResponse] = Field(default_factory=list)
