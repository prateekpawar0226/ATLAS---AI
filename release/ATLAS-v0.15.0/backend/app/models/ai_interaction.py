import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Integer, DateTime, JSON, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.session import Base


class AIInteraction(Base):
    """Stores observability, correlation tracing, and latency metrics for each AI Employee interaction."""
    __tablename__ = "ai_interactions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    request_id = Column(String(64), nullable=False, index=True)
    employee_id = Column(String(36), ForeignKey("employees.id", ondelete="CASCADE"), nullable=False, index=True)
    conversation_id = Column(String(36), ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    total_latency_ms = Column(Float, nullable=False, default=0.0)
    retrieval_latency_ms = Column(Float, nullable=False, default=0.0)
    model_latency_ms = Column(Float, nullable=False, default=0.0)
    tool_latency_ms = Column(Float, nullable=False, default=0.0)
    tool_call_count = Column(Integer, nullable=False, default=0)
    retrieval_count = Column(Integer, nullable=False, default=0)
    stages = Column(JSON, nullable=False, default=list)  # Structured trace stages
    status = Column(String(20), nullable=False, default="success", index=True)  # success, error
    error_category = Column(String(50), nullable=True)  # timeout, provider_error, validation, tool_error
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True)

    # Relationships
    employee = relationship("Employee", backref="ai_interactions")
    conversation = relationship("Conversation", backref="ai_interactions")
