from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict
from app.memory.base import MemoryType, MemoryStatus, MemorySource


class MemoryCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=1000, description="Text content of the memory to store")
    memory_type: MemoryType = Field(default=MemoryType.EXPLICIT_MEMORY, description="Category of memory")
    importance: float = Field(default=0.5, ge=0.0, le=1.0, description="Priority weight (0.0 to 1.0)")
    confidence: float = Field(default=1.0, ge=0.0, le=1.0, description="Confidence score (0.0 to 1.0)")
    user_scope_id: Optional[str] = Field(default=None, description="Optional user scope identifier")
    source_conversation_id: Optional[str] = Field(default=None, description="Source conversation ID")
    expires_at: Optional[datetime] = Field(default=None, description="Optional TTL expiration timestamp")


class MemoryUpdate(BaseModel):
    content: Optional[str] = Field(default=None, min_length=1, max_length=1000)
    importance: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    memory_type: Optional[MemoryType] = None
    status: Optional[MemoryStatus] = None
    expires_at: Optional[datetime] = None


class MemoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    employee_id: str
    user_scope_id: Optional[str] = None
    memory_type: str
    content: str
    source: str
    importance: float
    confidence: float
    status: str
    created_at: datetime
    updated_at: datetime
    last_accessed_at: Optional[datetime] = None
    expires_at: Optional[datetime] = None


class MemoryListResponse(BaseModel):
    memories: List[MemoryResponse]
    total_memories: int


class MemorySearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    top_k: int = Field(default=5, ge=1, le=20)
    user_scope_id: Optional[str] = None


class MemorySearchResponse(BaseModel):
    query: str
    results: List[MemoryResponse]
    total_results: int


class MemoryCleanupResponse(BaseModel):
    archived_count: int
    message: str
