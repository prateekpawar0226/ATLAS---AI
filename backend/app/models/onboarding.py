"""Onboarding progress and product milestone models."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, Integer, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class OnboardingProgress(Base):
    """Stores tenant-scoped user onboarding state and step progression."""
    __tablename__ = "onboarding_progress"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    current_step = Column(Integer, nullable=False, default=1)  # 1 to 10
    completed_steps = Column(JSON, nullable=False, default=list)  # List of step indices [1, 2, ...]
    selected_use_case = Column(String(60), nullable=True)  # e.g., "HR_SPECIALIST", "SUPPORT_SPECIALIST"
    is_completed = Column(Boolean, nullable=False, default=False, index=True)
    progress_data = Column(JSON, nullable=False, default=dict)  # Arbitrary step drafts (employee_name, etc.)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User")
    organization = relationship("Organization")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "organization_id": self.organization_id,
            "current_step": self.current_step,
            "completed_steps": self.completed_steps or [],
            "selected_use_case": self.selected_use_case,
            "is_completed": self.is_completed,
            "progress_data": self.progress_data or {},
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "completed_at": self.completed_at.isoformat() if self.completed_at else None,
        }


class ProductMilestone(Base):
    """Tracks organization-level product milestone achievements for activation scoring."""
    __tablename__ = "product_milestones"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False, index=True)
    milestone_key = Column(String(60), nullable=False, index=True)  # e.g., "FIRST_EMPLOYEE_CREATED", "FIRST_TASK_EXECUTED"
    achieved_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    metadata_json = Column(JSON, nullable=True)

    # Relationships
    organization = relationship("Organization")

    def to_dict(self):
        return {
            "id": self.id,
            "organization_id": self.organization_id,
            "milestone_key": self.milestone_key,
            "achieved_at": self.achieved_at.isoformat() if self.achieved_at else None,
            "metadata": self.metadata_json or {},
        }
