from enum import Enum
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class MemoryType(str, Enum):
    USER_PREFERENCE = "USER_PREFERENCE"
    TASK_CONTEXT = "TASK_CONTEXT"
    EXPLICIT_MEMORY = "EXPLICIT_MEMORY"


class MemoryStatus(str, Enum):
    ACTIVE = "ACTIVE"
    ARCHIVED = "ARCHIVED"
    DELETED = "DELETED"


class MemorySource(str, Enum):
    EXPLICIT_USER_REQUEST = "EXPLICIT_USER_REQUEST"
    CONVERSATION_EXTRACTION = "CONVERSATION_EXTRACTION"
    SYSTEM_GENERATED = "SYSTEM_GENERATED"


class MemoryCandidate(BaseModel):
    """Extracted or proposed candidate memory before persistence."""
    memory_type: MemoryType
    content: str = Field(..., min_length=1, max_length=1000)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    source: MemorySource = MemorySource.EXPLICIT_USER_REQUEST
    importance: float = Field(default=0.5, ge=0.0, le=1.0)
    expires_at: Optional[datetime] = None
