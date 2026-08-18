import uuid
from datetime import datetime, timezone
from typing import TYPE_CHECKING
from sqlalchemy import Column, String, DateTime, Text, JSON, ForeignKey, Index
from sqlalchemy.orm import relationship
from app.db.session import Base

if TYPE_CHECKING:
    from app.models.organization import Organization


class Insight(Base):
    """Stores deterministic organizational intelligence insights, alerts, and operational findings."""

    __tablename__ = "insights"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    type = Column(String(50), nullable=False, index=True)  # PERFORMANCE, RELIABILITY, SECURITY, WORKFLOW, CONNECTOR, APPROVAL, CAPACITY
    severity = Column(String(20), nullable=False, index=True)  # INFO, LOW, MEDIUM, HIGH, CRITICAL
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    evidence = Column(JSON, nullable=False, default=dict)
    status = Column(String(20), nullable=False, default="ACTIVE", index=True)  # ACTIVE, ACKNOWLEDGED, DISMISSED
    affected_entity_type = Column(String(50), nullable=True)  # employee, task, workflow_step, connector, guardrail
    affected_entity_id = Column(String(100), nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    organization = relationship("Organization", backref="insights")

    __table_args__ = (
        Index("ix_insights_org_status", "organization_id", "status"),
        Index("ix_insights_org_created", "organization_id", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<Insight(id='{self.id}', type='{self.type}', severity='{self.severity}', status='{self.status}')>"


class AnalyticsDailySnapshot(Base):
    """Optional aggregated snapshot table storing pre-computed daily rollups for historical analytics."""

    __tablename__ = "analytics_daily_snapshots"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    snapshot_date = Column(String(10), nullable=False, index=True)  # YYYY-MM-DD
    metric_category = Column(String(50), nullable=False, index=True)  # overview, tasks, reliability, usage, safety
    metrics = Column(JSON, nullable=False, default=dict)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    organization = relationship("Organization", backref="analytics_snapshots")

    __table_args__ = (
        Index("ix_analytics_snapshots_org_date", "organization_id", "snapshot_date"),
    )

    def __repr__(self) -> str:
        return f"<AnalyticsDailySnapshot(org='{self.organization_id}', date='{self.snapshot_date}', cat='{self.metric_category}')>"
