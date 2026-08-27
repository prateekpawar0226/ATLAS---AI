import uuid
from sqlalchemy import Column, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    created_by_user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    name = Column(String(120), nullable=False, index=True)
    role = Column(String(120), nullable=False, index=True)
    responsibilities = Column(Text, nullable=False)
    system_instructions = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="active", index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    organization = relationship("Organization", back_populates="employees")
    conversations = relationship("Conversation", back_populates="employee", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="employee", cascade="all, delete-orphan")
    chunks = relationship("DocumentChunk", back_populates="employee", cascade="all, delete-orphan")
    tool_executions = relationship("ToolExecution", back_populates="employee", cascade="all, delete-orphan")
    memories = relationship("Memory", back_populates="employee", cascade="all, delete-orphan")
    tasks = relationship("Task", back_populates="employee", cascade="all, delete-orphan")
    guardrail_events = relationship("GuardrailEvent", back_populates="employee", cascade="all, delete-orphan")
    review_requests = relationship("ReviewRequest", back_populates="employee", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Employee(id={self.id}, name={self.name}, role={self.role}, status={self.status})>"
