"""Server-authoritative feature flags model."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, Integer, DateTime, JSON
from sqlalchemy.sql import func
from app.db.session import Base


class FeatureFlag(Base):
    """Server-authoritative feature flag configuration."""
    __tablename__ = "feature_flags"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    key = Column(String(100), unique=True, nullable=False, index=True)  # e.g., "experimental_3d_motion", "connector_slack_v2"
    name = Column(String(150), nullable=False)
    description = Column(String(255), nullable=True)
    is_enabled = Column(Boolean, nullable=False, default=False)
    is_global = Column(Boolean, nullable=False, default=True)  # If true, applies to all organizations unless overridden
    target_org_ids = Column(JSON, nullable=False, default=list)  # Specific org IDs where enabled
    rollout_percentage = Column(Integer, nullable=False, default=100)  # 0 to 100
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "key": self.key,
            "name": self.name,
            "description": self.description,
            "is_enabled": self.is_enabled,
            "is_global": self.is_global,
            "target_org_ids": self.target_org_ids or [],
            "rollout_percentage": self.rollout_percentage,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
