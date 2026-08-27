import uuid
from sqlalchemy import Column, String, Text, DateTime, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class GuardrailEvent(Base):
    """Audit log record of security and reliability evaluations across all subsystems."""
    __tablename__ = "guardrail_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    decision = Column(String(20), nullable=False, default="ALLOW", index=True)
    category = Column(String(50), nullable=False, index=True)
    rule_id = Column(String(100), nullable=True)
    confidence = Column(Float, nullable=False, default=1.0)
    reason_safe = Column(Text, nullable=True)
    employee_id = Column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    conversation_id = Column(String(36), nullable=True, index=True)
    task_id = Column(String(36), nullable=True, index=True)
    sanitized_payload = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    organization = relationship("Organization", back_populates="guardrail_events")
    employee = relationship("Employee", back_populates="guardrail_events")

    def __repr__(self) -> str:
        return f"<GuardrailEvent(id={self.id}, type={self.event_type}, decision={self.decision}, org={self.organization_id})>"


class ReviewRequest(Base):
    """Human review request generated when a guardrail rule triggers a REVIEW decision."""
    __tablename__ = "review_requests"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    employee_id = Column(String(36), ForeignKey("employees.id"), nullable=False, index=True)
    conversation_id = Column(String(36), nullable=True, index=True)
    task_id = Column(String(36), nullable=True, index=True)
    step_id = Column(String(36), nullable=True)
    category = Column(String(50), nullable=False)
    severity = Column(String(20), nullable=False, default="MEDIUM")
    summary = Column(Text, nullable=False)
    safe_context = Column(JSON, nullable=True)
    status = Column(String(20), nullable=False, default="PENDING", index=True)
    decision_reason = Column(Text, nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    resolved_by = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    organization = relationship("Organization", back_populates="review_requests")
    employee = relationship("Employee", back_populates="review_requests")

    def __repr__(self) -> str:
        return f"<ReviewRequest(id={self.id}, category={self.category}, status={self.status}, org={self.organization_id})>"
