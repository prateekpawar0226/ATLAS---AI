"""Security models for technical control registries, incidents, reviews, and risk acceptance."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base


class SecurityControl(Base):
    """Catalog of technical security controls and verification evidence."""
    __tablename__ = "security_controls"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    control_id = Column(String(64), unique=True, nullable=False, index=True)
    category = Column(String(64), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    implementation_status = Column(String(32), nullable=False, default="IMPLEMENTED", index=True)
    evidence_reference = Column(String(255), nullable=True)
    last_verified_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    owner_role = Column(String(32), default="ADMIN", nullable=False)
    severity_if_missing = Column(String(32), default="HIGH", nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "control_id": self.control_id,
            "category": self.category,
            "title": self.title,
            "description": self.description,
            "implementation_status": self.implementation_status,
            "evidence_reference": self.evidence_reference,
            "last_verified_at": self.last_verified_at.isoformat() if self.last_verified_at else None,
            "owner_role": self.owner_role,
            "severity_if_missing": self.severity_if_missing,
        }


class SecurityIncident(Base):
    """Immutable log of technical security incidents and containment lifecycle."""
    __tablename__ = "security_incidents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    category = Column(String(64), nullable=False, index=True)
    severity = Column(String(32), nullable=False, default="MEDIUM", index=True)
    status = Column(String(32), nullable=False, default="DETECTED", index=True)
    summary = Column(String(500), nullable=False)
    details = Column(JSON, nullable=True)
    evidence_reference = Column(String(255), nullable=True)
    detected_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    resolved_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "organization_id": self.organization_id,
            "category": self.category,
            "severity": self.severity,
            "status": self.status,
            "summary": self.summary,
            "details": self.details or {},
            "evidence_reference": self.evidence_reference,
            "detected_at": self.detected_at.isoformat() if self.detected_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class SecurityReview(Base):
    """Security review findings and vulnerability mitigation tracking."""
    __tablename__ = "security_reviews"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True, index=True)
    control_id = Column(String(64), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    severity = Column(String(32), nullable=False, default="MEDIUM")
    status = Column(String(32), nullable=False, default="OPEN", index=True)
    affected_component = Column(String(128), nullable=False)
    mitigation_plan = Column(Text, nullable=True)
    evidence = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    risk_acceptances = relationship("RiskAcceptance", back_populates="review", cascade="all, delete-orphan")


class RiskAcceptance(Base):
    """Explicit authorized acceptance of residual technical risk."""
    __tablename__ = "risk_acceptances"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(String(36), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=True, index=True)
    review_id = Column(String(36), ForeignKey("security_reviews.id", ondelete="CASCADE"), nullable=False, index=True)
    risk_description = Column(Text, nullable=False)
    justification = Column(Text, nullable=False)
    owner_role = Column(String(32), default="OWNER", nullable=False)
    status = Column(String(32), default="ACTIVE", nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    review = relationship("SecurityReview", back_populates="risk_acceptances")
