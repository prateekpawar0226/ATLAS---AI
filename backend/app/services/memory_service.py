import uuid
from datetime import datetime, timezone
from typing import List, Optional, Tuple, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.core.config import settings
from app.models.memory import Memory, MemoryAuditLog
from app.models.employee import Employee
from app.memory.base import MemoryType, MemoryStatus, MemorySource, MemoryCandidate
from app.memory.extractor import RuleBasedMemoryExtractor
from app.memory.consolidation import normalize_memory_content, are_memories_duplicate
from app.memory.retrieval import rank_memories


class MemoryService:
    """Core domain service for managing the AI Employee memory lifecycle, retrieval,
    deduplication, secret sanitization, and audit trails.
    """

    _extractor = RuleBasedMemoryExtractor()

    @classmethod
    def record_audit_event(
        cls,
        db: Session,
        memory_id: str,
        employee_id: str,
        action: str,
        actor: str = "system",
        details: Optional[Dict[str, Any]] = None,
    ) -> MemoryAuditLog:
        """Records an audit event for a memory lifecycle action."""
        audit_entry = MemoryAuditLog(
            id=str(uuid.uuid4()),
            memory_id=memory_id,
            action=action,
            actor_id=actor,
            details=details or {},
            created_at=datetime.now(timezone.utc),
        )
        db.add(audit_entry)
        db.commit()
        db.refresh(audit_entry)
        return audit_entry

    @classmethod
    def create_memory(
        cls,
        db: Session,
        employee_id: str,
        content: str,
        memory_type: MemoryType = MemoryType.EXPLICIT_MEMORY,
        confidence: float = 1.0,
        importance: float = 0.5,
        source: MemorySource = MemorySource.EXPLICIT_USER_REQUEST,
        user_scope_id: Optional[str] = None,
        source_conversation_id: Optional[str] = None,
        expires_at: Optional[datetime] = None,
        actor: str = "user",
        organization_id: Optional[str] = None,
    ) -> Memory:
        """Creates or consolidates a memory with secret validation and duplicate checking."""
        # 1. Verify employee exists and is active
        emp_query = db.query(Employee).filter(Employee.id == employee_id)
        if organization_id:
            emp_query = emp_query.filter(Employee.organization_id == organization_id)
        employee = emp_query.first()
        if not employee:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Employee {employee_id} not found")
        if employee.status == "archived":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot add memories to an archived employee")

        # 2. Content validation & length constraint
        clean_content = content.strip()
        if not clean_content:
            raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Memory content cannot be empty")
        if len(clean_content) > settings.MAX_MEMORY_CONTENT_LENGTH:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail=f"Memory content exceeds maximum length of {settings.MAX_MEMORY_CONTENT_LENGTH} characters",
            )

        # 3. Security check: Reject secrets / credentials
        if cls._extractor.contains_secret(clean_content):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Security policy violation: credentials, API keys, and passwords cannot be stored in memory",
            )

        # 4. Scope handling
        scope_id = user_scope_id or settings.DEFAULT_USER_SCOPE_ID
        normalized = normalize_memory_content(clean_content)

        # 5. Deduplication & Consolidation Check
        active_memories = (
            db.query(Memory)
            .filter(
                Memory.employee_id == employee_id,
                Memory.user_scope_id == scope_id,
                Memory.status == MemoryStatus.ACTIVE.value,
            )
            .all()
        )

        for existing in active_memories:
            if are_memories_duplicate(existing.content, clean_content):
                # Update existing memory with fresh timestamp and highest confidence/importance
                existing.updated_at = datetime.now(timezone.utc)
                if confidence > existing.confidence:
                    existing.confidence = confidence
                if importance > existing.importance:
                    existing.importance = importance
                if expires_at:
                    existing.expires_at = expires_at

                db.commit()
                db.refresh(existing)
                cls.record_audit_event(
                    db=db,
                    memory_id=existing.id,
                    employee_id=employee_id,
                    action="UPDATED",
                    actor=actor,
                    details={"action": "consolidated_duplicate", "importance": existing.importance},
                )
                return existing

        # 6. Capacity Check
        memory_count = db.query(Memory).filter(Memory.employee_id == employee_id, Memory.status == MemoryStatus.ACTIVE.value).count()
        if memory_count >= settings.MAX_MEMORIES_PER_EMPLOYEE:
            cls.prune_least_important(db, employee_id)

        # 7. Persist New Memory
        final_org_id = organization_id or employee.organization_id
        new_memory = Memory(
            id=str(uuid.uuid4()),
            organization_id=final_org_id,
            employee_id=employee_id,
            user_scope_id=scope_id,
            memory_type=memory_type.value if hasattr(memory_type, "value") else str(memory_type),
            content=clean_content,
            normalized_content=normalized,
            source=source.value if hasattr(source, "value") else str(source),
            source_conversation_id=source_conversation_id,
            importance=max(0.0, min(1.0, float(importance))),
            confidence=max(0.0, min(1.0, float(confidence))),
            status=MemoryStatus.ACTIVE.value,
            expires_at=expires_at,
        )

        db.add(new_memory)
        db.commit()
        db.refresh(new_memory)

        cls.record_audit_event(
            db=db,
            memory_id=new_memory.id,
            employee_id=employee_id,
            action="CREATED",
            actor=actor,
            details={"memory_type": new_memory.memory_type, "source": new_memory.source},
        )

        return new_memory

    @classmethod
    def get_memory(cls, db: Session, memory_id: str, employee_id: Optional[str] = None, organization_id: Optional[str] = None) -> Memory:
        """Retrieves a memory item by ID, enforcing employee and tenant isolation when specified."""
        query = db.query(Memory).filter(Memory.id == memory_id)
        if employee_id:
            query = query.filter(Memory.employee_id == employee_id)
        if organization_id:
            query = query.filter(Memory.organization_id == organization_id)
        memory = query.first()
        if not memory:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Memory {memory_id} not found")
        return memory

    @classmethod
    def list_memories(
        cls,
        db: Session,
        employee_id: str,
        user_scope_id: Optional[str] = None,
        memory_type: Optional[str] = None,
        status_filter: Optional[str] = "ACTIVE",
        limit: int = 100,
        organization_id: Optional[str] = None,
    ) -> List[Memory]:
        """Lists memories for an employee with optional type, status, scope, and tenant filters."""
        query = db.query(Memory).filter(Memory.employee_id == employee_id)
        if organization_id:
            query = query.filter(Memory.organization_id == organization_id)

        if user_scope_id:
            query = query.filter(Memory.user_scope_id == user_scope_id)
        if memory_type:
            query = query.filter(Memory.memory_type == memory_type)
        if status_filter:
            query = query.filter(Memory.status == status_filter)

        return query.order_by(Memory.created_at.desc()).limit(limit).all()

    @classmethod
    def update_memory(
        cls,
        db: Session,
        memory_id: str,
        employee_id: Optional[str] = None,
        content: Optional[str] = None,
        importance: Optional[float] = None,
        memory_type: Optional[str] = None,
        status_update: Optional[str] = None,
        expires_at: Optional[datetime] = None,
        actor: str = "user",
    ) -> Memory:
        """Updates an existing memory record."""
        memory = cls.get_memory(db, memory_id=memory_id, employee_id=employee_id)

        changes: Dict[str, Any] = {}
        if content is not None:
            clean_content = content.strip()
            if not clean_content:
                raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Memory content cannot be empty")
            if len(clean_content) > settings.MAX_MEMORY_CONTENT_LENGTH:
                raise HTTPException(
                    status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                    detail=f"Memory content exceeds maximum length of {settings.MAX_MEMORY_CONTENT_LENGTH} characters",
                )
            if cls._extractor.contains_secret(clean_content):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Security policy violation: credentials, API keys, and passwords cannot be stored in memory",
                )
            memory.content = clean_content
            memory.normalized_content = normalize_memory_content(clean_content)
            changes["content"] = "updated"

        if importance is not None:
            memory.importance = max(0.0, min(1.0, float(importance)))
            changes["importance"] = memory.importance

        if memory_type is not None:
            memory.memory_type = memory_type
            changes["memory_type"] = memory_type

        if status_update is not None:
            if status_update.upper() not in [MemoryStatus.ACTIVE.value, MemoryStatus.ARCHIVED.value, MemoryStatus.DELETED.value]:
                raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"Invalid status: {status_update}")
            memory.status = status_update.upper()
            changes["status"] = memory.status
            if memory.status == MemoryStatus.DELETED.value:
                memory.deleted_at = datetime.now(timezone.utc)

        if expires_at is not None:
            memory.expires_at = expires_at
            changes["expires_at"] = str(expires_at)

        memory.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(memory)

        action = "ARCHIVED" if memory.status == MemoryStatus.ARCHIVED.value else "UPDATED"
        cls.record_audit_event(
            db=db,
            memory_id=memory.id,
            employee_id=memory.employee_id,
            action=action,
            actor=actor,
            details=changes,
        )
        return memory

    @classmethod
    def delete_memory(cls, db: Session, memory_id: str, employee_id: Optional[str] = None, actor: str = "user") -> Memory:
        """Soft-deletes a memory record so it is excluded from future retrieval."""
        memory = cls.get_memory(db, memory_id=memory_id, employee_id=employee_id)
        memory.status = MemoryStatus.DELETED.value
        memory.deleted_at = datetime.now(timezone.utc)
        memory.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(memory)

        cls.record_audit_event(
            db=db,
            memory_id=memory.id,
            employee_id=memory.employee_id,
            action="DELETED",
            actor=actor,
            details={"deleted_at": str(memory.deleted_at)},
        )
        return memory

    @classmethod
    def search_memories(
        cls,
        db: Session,
        employee_id: str,
        query: str,
        user_scope_id: Optional[str] = None,
        top_k: int = 5,
    ) -> List[Memory]:
        """Retrieves and ranks relevant, active, non-expired memories for an employee interaction."""
        now = datetime.now(timezone.utc)
        scope_id = user_scope_id or settings.DEFAULT_USER_SCOPE_ID

        # Query only active, non-deleted memories for this employee & scope
        query_set = (
            db.query(Memory)
            .filter(
                Memory.employee_id == employee_id,
                Memory.user_scope_id == scope_id,
                Memory.status == MemoryStatus.ACTIVE.value,
                (Memory.expires_at.is_(None) | (Memory.expires_at > now)),
            )
            .all()
        )

        if not query_set:
            return []

        # Rank using composite scoring formula (Relevance * Confidence * Importance * Recency)
        ranked = rank_memories(memories=query_set, query=query, top_k=top_k)

        # Update last_accessed_at and record audit event
        for mem in ranked:
            mem.last_accessed_at = now
            cls.record_audit_event(
                db=db,
                memory_id=mem.id,
                employee_id=employee_id,
                action="ACCESSED",
                actor="retrieval_engine",
                details={"query": query},
            )

        db.commit()
        return ranked

    @classmethod
    def process_message_for_memories(
        cls,
        db: Session,
        employee_id: str,
        user_message: str,
        conversation_id: Optional[str] = None,
        user_scope_id: Optional[str] = None,
    ) -> List[Memory]:
        """Extracts and persists high-confidence candidate memories from a user message."""
        candidates = cls._extractor.extract_candidates(user_message)
        created_memories: List[Memory] = []

        for cand in candidates:
            # Store if confidence meets the threshold
            if cand.confidence >= settings.MEMORY_CONFIDENCE_THRESHOLD:
                try:
                    mem = cls.create_memory(
                        db=db,
                        employee_id=employee_id,
                        content=cand.content,
                        memory_type=cand.memory_type,
                        confidence=cand.confidence,
                        importance=cand.importance,
                        source=cand.source,
                        user_scope_id=user_scope_id,
                        source_conversation_id=conversation_id,
                        expires_at=cand.expires_at,
                        actor="auto_extractor",
                    )
                    created_memories.append(mem)
                except HTTPException:
                    # Ignore invalid candidates gracefully
                    pass

        return created_memories

    @classmethod
    def cleanup_expired_memories(cls, db: Session, employee_id: Optional[str] = None) -> int:
        """Finds and archives active memories past their expiration timestamp."""
        now = datetime.now(timezone.utc)
        query = db.query(Memory).filter(
            Memory.status == MemoryStatus.ACTIVE.value,
            Memory.expires_at.isnot(None),
            Memory.expires_at <= now,
        )
        if employee_id:
            query = query.filter(Memory.employee_id == employee_id)

        expired_list = query.all()
        for mem in expired_list:
            mem.status = MemoryStatus.ARCHIVED.value
            mem.updated_at = now
            cls.record_audit_event(
                db=db,
                memory_id=mem.id,
                employee_id=mem.employee_id,
                action="ARCHIVED",
                actor="cleanup_service",
                details={"reason": "expired_ttl", "expires_at": str(mem.expires_at)},
            )

        db.commit()
        return len(expired_list)
