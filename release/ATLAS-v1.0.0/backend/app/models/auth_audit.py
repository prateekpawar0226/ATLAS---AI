"""Audit log model for authentication and membership events."""

import uuid
from sqlalchemy import Column, String, DateTime, JSON
from sqlalchemy.sql import func
from app.db.session import Base


class AuthAuditEvent(Base):
    """Immutable audit record of authentication and membership changes."""
    __tablename__ = "auth_audit_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), nullable=True, index=True)
    organization_id = Column(String(36), nullable=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)  # REGISTER_SUCCESS, LOGIN_SUCCESS, LOGIN_FAILURE, etc.
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(255), nullable=True)
    details = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def __repr__(self) -> str:
        return f"<AuthAuditEvent(id={self.id}, type={self.event_type}, user={self.user_id})>"
