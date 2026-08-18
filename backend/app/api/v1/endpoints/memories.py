from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.memory import (
    MemoryCreate,
    MemoryUpdate,
    MemoryResponse,
    MemoryListResponse,
    MemorySearchRequest,
    MemorySearchResponse,
    MemoryCleanupResponse,
)
from app.services.memory_service import MemoryService

router = APIRouter()


@router.post(
    "/employees/{employee_id}/memories",
    response_model=MemoryResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create or record an explicit memory for an AI Employee",
)
def create_memory(
    employee_id: str,
    payload: MemoryCreate,
    db: Session = Depends(get_db),
) -> MemoryResponse:
    """Stores an explicit user preference, task context, or custom memory for an AI Employee."""
    return MemoryService.create_memory(
        db=db,
        employee_id=employee_id,
        content=payload.content,
        memory_type=payload.memory_type,
        confidence=payload.confidence,
        importance=payload.importance,
        user_scope_id=payload.user_scope_id,
        source_conversation_id=payload.source_conversation_id,
        expires_at=payload.expires_at,
        actor="user_api",
    )


@router.get(
    "/employees/{employee_id}/memories",
    response_model=MemoryListResponse,
    summary="List active or archived memories for an AI Employee",
)
def list_memories(
    employee_id: str,
    user_scope_id: Optional[str] = Query(None, description="Optional user scope identifier filter"),
    memory_type: Optional[str] = Query(None, description="Optional filter by memory type (USER_PREFERENCE, TASK_CONTEXT, EXPLICIT_MEMORY)"),
    status: Optional[str] = Query("ACTIVE", description="Filter by status (ACTIVE, ARCHIVED, DELETED)"),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> MemoryListResponse:
    """Lists memories scoped to the specified employee and filters."""
    memories = MemoryService.list_memories(
        db=db,
        employee_id=employee_id,
        user_scope_id=user_scope_id,
        memory_type=memory_type,
        status_filter=status,
        limit=limit,
    )
    return MemoryListResponse(memories=memories, total_memories=len(memories))


@router.get(
    "/memories/{memory_id}",
    response_model=MemoryResponse,
    summary="Get a single memory record by ID",
)
def get_memory(
    memory_id: str,
    db: Session = Depends(get_db),
) -> MemoryResponse:
    """Retrieves an individual memory item."""
    return MemoryService.get_memory(db=db, memory_id=memory_id)


@router.patch(
    "/memories/{memory_id}",
    response_model=MemoryResponse,
    summary="Update an existing memory item",
)
def update_memory(
    memory_id: str,
    payload: MemoryUpdate,
    db: Session = Depends(get_db),
) -> MemoryResponse:
    """Updates the content, importance, status, or expiration of a memory item."""
    return MemoryService.update_memory(
        db=db,
        memory_id=memory_id,
        content=payload.content,
        importance=payload.importance,
        memory_type=payload.memory_type.value if payload.memory_type else None,
        status_update=payload.status.value if payload.status else None,
        expires_at=payload.expires_at,
        actor="user_api",
    )


@router.delete(
    "/memories/{memory_id}",
    response_model=MemoryResponse,
    summary="Soft-delete a memory item",
)
def delete_memory(
    memory_id: str,
    db: Session = Depends(get_db),
) -> MemoryResponse:
    """Soft-deletes a memory item, excluding it from future retrieval while preserving auditability."""
    return MemoryService.delete_memory(db=db, memory_id=memory_id, actor="user_api")


@router.post(
    "/employees/{employee_id}/memories/search",
    response_model=MemorySearchResponse,
    summary="Search relevant active memories for an employee",
)
def search_memories(
    employee_id: str,
    payload: MemorySearchRequest,
    db: Session = Depends(get_db),
) -> MemorySearchResponse:
    """Retrieves and ranks the top relevant active memories for a given query."""
    results = MemoryService.search_memories(
        db=db,
        employee_id=employee_id,
        query=payload.query,
        user_scope_id=payload.user_scope_id,
        top_k=payload.top_k,
    )
    return MemorySearchResponse(query=payload.query, results=results, total_results=len(results))


@router.post(
    "/employees/{employee_id}/memories/cleanup",
    response_model=MemoryCleanupResponse,
    summary="Archive expired memories past their TTL",
)
def cleanup_memories(
    employee_id: str,
    db: Session = Depends(get_db),
) -> MemoryCleanupResponse:
    """Archives active memories that have passed their expiration timestamp."""
    count = MemoryService.cleanup_expired_memories(db=db, employee_id=employee_id)
    return MemoryCleanupResponse(
        archived_count=count,
        message=f"Successfully archived {count} expired memories for employee {employee_id}.",
    )
