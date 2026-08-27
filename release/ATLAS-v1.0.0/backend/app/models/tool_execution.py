import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any, Dict, Optional
from sqlalchemy import Column, String, DateTime, Float, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.db.session import Base

if TYPE_CHECKING:
    from app.models.employee import Employee
    from app.models.conversation import Conversation


class ToolExecution(Base):
    """Represents an audited execution of a tool invoked by an AI Employee during a conversation."""

    __tablename__ = "tool_executions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    employee_id = Column(
        String(36),
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    conversation_id = Column(
        String(36),
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tool_name = Column(String(100), nullable=False, index=True)
    status = Column(String(20), nullable=False, default="success", index=True)  # success, error, permission_denied
    input_metadata = Column(JSON, nullable=False, default=dict)
    output_metadata = Column(JSON, nullable=False, default=dict)
    error_message = Column(Text, nullable=True)
    duration_ms = Column(Float, nullable=False, default=0.0)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )

    # Relationships
    employee = relationship("Employee", back_populates="tool_executions")
    conversation = relationship("Conversation", back_populates="tool_executions")

    def __repr__(self) -> str:
        return f"<ToolExecution(id='{self.id}', tool='{self.tool_name}', status='{self.status}', duration={self.duration_ms}ms)>"
