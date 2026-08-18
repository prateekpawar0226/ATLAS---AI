import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Float, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.db.session import Base


class Memory(Base):
    """Stores learned user preferences, task context, and explicit memories for an AI Employee."""
    __tablename__ = "memories"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    employee_id = Column(String(36), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    user_scope_id = Column(String(64), nullable=True, default="default_user", index=True)
    memory_type = Column(String(30), nullable=False, index=True)  # USER_PREFERENCE, TASK_CONTEXT, EXPLICIT_MEMORY
    content = Column(Text, nullable=False)
    normalized_content = Column(Text, nullable=False, index=True)
    source = Column(String(40), nullable=False, default="EXPLICIT_USER_REQUEST")  # EXPLICIT_USER_REQUEST, CONVERSATION_EXTRACTION, SYSTEM_GENERATED
    source_conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="SET NULL"), nullable=True, index=True)
    importance = Column(Float, nullable=False, default=0.5)  # 0.0 to 1.0
    confidence = Column(Float, nullable=False, default=1.0)  # 0.0 to 1.0
    status = Column(String(20), nullable=False, default="ACTIVE", index=True)  # ACTIVE, ARCHIVED, DELETED
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    last_accessed_at = Column(DateTime(timezone=True), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True, index=True)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    employee = relationship("Employee", back_populates="memories")
    conversation = relationship("Conversation", backref="memories")
    audit_logs = relationship("MemoryAuditLog", back_populates="memory", cascade="all, delete-orphan")


class MemoryAuditLog(Base):
    """Stores auditable tracking events for memory lifecycle actions."""
    __tablename__ = "memory_audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    memory_id = Column(String(36), ForeignKey("memories.id", ondelete="CASCADE"), nullable=False, index=True)
    action = Column(String(30), nullable=False, index=True)  # CREATED, RETRIEVED, UPDATED, DELETED, CLEANED
    actor_id = Column(String(64), nullable=False, default="system")
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    memory = relationship("Memory", back_populates="audit_logs")
