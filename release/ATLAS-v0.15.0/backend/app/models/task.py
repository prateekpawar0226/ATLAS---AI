import uuid
from sqlalchemy import Column, String, Text, DateTime, Integer, Boolean, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class Task(Base):
    """Persistent task representing a structured multi-step workflow request."""
    __tablename__ = "tasks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    created_by_user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    employee_id = Column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    conversation_id = Column(String(36), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(30), nullable=False, default="PENDING", index=True)
    priority = Column(String(20), nullable=False, default="MEDIUM")
    total_steps = Column(Integer, nullable=False, default=0)
    completed_steps = Column(Integer, nullable=False, default=0)
    error_category = Column(String(50), nullable=True)
    error_message_safe = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    organization = relationship("Organization", back_populates="tasks")
    employee = relationship("Employee", back_populates="tasks")
    steps = relationship("TaskStep", back_populates="task", cascade="all, delete-orphan", order_by="TaskStep.sequence")
    approvals = relationship("Approval", back_populates="task", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Task(id={self.id}, title={self.title}, status={self.status}, org={self.organization_id})>"


class TaskStep(Base):
    """Individual executable step within a task workflow."""
    __tablename__ = "task_steps"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=False, index=True)
    sequence = Column(Integer, nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    step_type = Column(String(30), nullable=False)
    status = Column(String(30), nullable=False, default="PENDING")
    tool_name = Column(String(100), nullable=True)
    input_reference = Column(JSON, nullable=True)
    output_reference = Column(JSON, nullable=True)
    requires_approval = Column(Boolean, nullable=False, default=False)
    risk_level = Column(String(20), nullable=False, default="LOW")
    execution_key = Column(String(36), nullable=True, unique=True)
    retry_count = Column(Integer, nullable=False, default=0)
    max_retries = Column(Integer, nullable=False, default=3)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    error_category = Column(String(50), nullable=True)
    error_message_safe = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    task = relationship("Task", back_populates="steps")
    approvals = relationship("Approval", back_populates="step", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<TaskStep(id={self.id}, seq={self.sequence}, type={self.step_type}, status={self.status})>"


class Approval(Base):
    """Records human approval decisions for task workflow gates."""
    __tablename__ = "approvals"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=False, index=True)
    step_id = Column(String(36), ForeignKey("task_steps.id"), nullable=False, index=True)
    requested_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    requested_by = Column(String(100), nullable=True, default="system")
    decision = Column(String(20), nullable=False, default="PENDING")
    decided_at = Column(DateTime(timezone=True), nullable=True)
    decision_reason = Column(Text, nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    action_summary = Column(Text, nullable=True)
    risk_level = Column(String(20), nullable=True)
    tool_name = Column(String(100), nullable=True)

    # Relationships
    task = relationship("Task", back_populates="approvals")
    step = relationship("TaskStep", back_populates="approvals")

    def __repr__(self) -> str:
        return f"<Approval(id={self.id}, decision={self.decision}, step={self.step_id})>"
