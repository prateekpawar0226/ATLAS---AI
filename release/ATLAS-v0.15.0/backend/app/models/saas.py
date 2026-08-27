"""Database models for SaaS Control Plane, Plans, Quotas & Usage Governance."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.db.session import Base


class Plan(Base):
    """Represents a product plan tier (e.g. FREE, STARTER, PRO, BUSINESS, ENTERPRISE)."""
    __tablename__ = "plans"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(String(20), nullable=False, default="ACTIVE", index=True)  # ACTIVE, INACTIVE, ARCHIVED
    version = Column(Integer, nullable=False, default=1)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    versions = relationship("PlanVersion", back_populates="plan", cascade="all, delete-orphan")


class PlanVersion(Base):
    """Immutable version of a Plan defining specific entitlements and quota allocations."""
    __tablename__ = "plan_versions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    plan_id = Column(
        String(36),
        ForeignKey("plans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version = Column(Integer, nullable=False)
    entitlements = Column(JSON, nullable=False, default=dict)
    quotas = Column(JSON, nullable=False, default=dict)
    effective_from = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    plan = relationship("Plan", back_populates="versions")

    __table_args__ = (
        UniqueConstraint("plan_id", "version", name="uq_plan_version"),
    )


class OrganizationPlanAssignment(Base):
    """Tracks the plan assignment, version, trial lifecycle, and custom overrides for an organization."""
    __tablename__ = "organization_plan_assignments"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    plan_id = Column(
        String(36),
        ForeignKey("plans.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    plan_version_id = Column(
        String(36),
        ForeignKey("plan_versions.id", ondelete="RESTRICT"),
        nullable=True,
        index=True,
    )
    status = Column(String(20), nullable=False, default="ACTIVE", index=True)  # TRIAL, ACTIVE, SUSPENDED, GRACE, CANCELLED
    trial_starts_at = Column(DateTime(timezone=True), nullable=True)
    trial_ends_at = Column(DateTime(timezone=True), nullable=True)
    grace_ends_at = Column(DateTime(timezone=True), nullable=True)
    custom_quota_overrides = Column(JSON, nullable=True, default=dict)
    custom_entitlement_overrides = Column(JSON, nullable=True, default=dict)
    assigned_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    plan = relationship("Plan")
    plan_version = relationship("PlanVersion")


class UsageRecord(Base):
    """Immutable accounting record tracking consumed quantity of a specific SaaS metric."""
    __tablename__ = "usage_records"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    metric = Column(String(50), nullable=False, index=True)
    quantity = Column(Float, nullable=False, default=1.0)
    source = Column(String(50), nullable=False)  # AI_INTERACTION, TASK, WORKFLOW, TOOL, CONNECTOR, DOCUMENT, MEMORY, EXPORT, USER
    reference_id = Column(String(100), nullable=True)
    usage_event_key = Column(String(100), nullable=True, index=True)
    period_bucket = Column(String(20), nullable=False, index=True)  # e.g., "2026-08", "2026-08-18", "LIFETIME"
    occurred_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint("organization_id", "usage_event_key", name="uq_org_usage_event_key"),
    )


class QuotaReservation(Base):
    """Temporary reservation holding quota before an expensive operation commits or releases."""
    __tablename__ = "quota_reservations"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    metric = Column(String(50), nullable=False, index=True)
    quantity = Column(Float, nullable=False, default=1.0)
    reservation_key = Column(String(100), nullable=False, index=True)
    status = Column(String(20), nullable=False, default="RESERVED", index=True)  # RESERVED, COMMITTED, RELEASED, EXPIRED
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class SaaSAuditEvent(Base):
    """Audit trail for SaaS plan assignments, quota changes, trial lifecycle, and overrides."""
    __tablename__ = "saas_audit_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = Column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    event_type = Column(String(50), nullable=False, index=True)  # PLAN_ASSIGNED, STATUS_CHANGED, QUOTA_OVERRIDDEN, QUOTA_EXHAUSTED, RESERVATION_FAILED
    action = Column(String(50), nullable=False)
    details = Column(JSON, nullable=False, default=dict)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
