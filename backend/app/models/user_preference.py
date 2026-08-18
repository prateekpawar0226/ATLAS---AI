"""User UI/UX preferences model."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class UserPreference(Base):
    """Stores user interface preferences (theme, reduced motion, timezone, etc.)."""
    __tablename__ = "user_preferences"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    theme = Column(String(20), nullable=False, default="dark")  # dark, light, system
    reduced_motion = Column(Boolean, nullable=False, default=False)
    timezone = Column(String(50), nullable=False, default="UTC")
    notifications_enabled = Column(Boolean, nullable=False, default=True)
    default_org_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True)
    default_employee_id = Column(String(36), ForeignKey("employees.id", ondelete="SET NULL"), nullable=True)
    tour_completed = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    user = relationship("User")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "theme": self.theme,
            "reduced_motion": self.reduced_motion,
            "timezone": self.timezone,
            "notifications_enabled": self.notifications_enabled,
            "default_org_id": self.default_org_id,
            "default_employee_id": self.default_employee_id,
            "tour_completed": self.tour_completed,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
