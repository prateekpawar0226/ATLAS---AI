"""Privacy models for data retention settings, portability export records, and deletion requests."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Boolean, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.session import Base


class PrivacySetting(Base):
    """Organization-level technical privacy and data retention configuration."""
    __tablename__ = "privacy_settings"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    conversation_retention_days = Column(Integer, default=365, nullable=False)
    memory_retention_days = Column(Integer, default=730, nullable=False)
    audit_retention_days = Column(Integer, default=1095, nullable=False)
    analytics_participation = Column(Boolean, default=True, nullable=False)
    data_processing_status = Column(String(32), default="ACTIVE", nullable=False)
    connector_data_handling = Column(String(32), default="DATA_MINIMIZED", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "organization_id": self.organization_id,
            "conversation_retention_days": self.conversation_retention_days,
            "memory_retention_days": self.memory_retention_days,
            "audit_retention_days": self.audit_retention_days,
            "analytics_participation": self.analytics_participation,
            "data_processing_status": self.data_processing_status,
            "connector_data_handling": self.connector_data_handling,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class DataExportRecord(Base):
    """Customer data portability export request metadata."""
    __tablename__ = "data_exports"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    requested_by_user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(32), default="PENDING", nullable=False, index=True)  # PENDING, COMPLETED, FAILED
    export_type = Column(String(32), default="FULL_PORTABILITY", nullable=False)
    archive_filename = Column(String(255), nullable=True)
    size_bytes = Column(Integer, default=0, nullable=False)
    sha256 = Column(String(64), nullable=True)
    expires_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)


class DataDeletionRequest(Base):
    """Customer data deletion request tracking."""
    __tablename__ = "data_deletion_requests"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    requested_by_user_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    scope = Column(String(32), default="ORGANIZATION", nullable=False)
    status = Column(String(32), default="REQUESTED", nullable=False, index=True)  # REQUESTED, CONFIRMED, PROCESSING, COMPLETED
    scheduled_for = Column(DateTime(timezone=True), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
