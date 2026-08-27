"""Database models for Enterprise Integrations, Connector Connections, Employee Permissions, and Auditing."""

import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from app.db.session import Base


class ConnectorConnection(Base):
    """Represents an external system connection authorized for an organization tenant."""
    __tablename__ = "connector_connections"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    connector_type = Column(String(50), nullable=False, index=True)  # google_drive, slack, microsoft_graph, calendar
    display_name = Column(String(100), nullable=False)
    status = Column(String(30), nullable=False, default="CONNECTED", index=True)  # CONNECTED, DISCONNECTED, ERROR, REVOKED, PENDING
    external_account_id = Column(String(100), nullable=True)  # e.g., user@company.com or workspace_id
    scopes = Column(JSON, nullable=True, default=list)
    encrypted_credentials = Column(Text, nullable=True)  # Authenticated encrypted JSON token payload (never raw)
    created_by_user_id = Column(
        String(36),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    last_health_check_at = Column(DateTime(timezone=True), nullable=True)
    health_details = Column(JSON, nullable=True, default=dict)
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

    # Relationships
    organization = relationship("Organization", backref="connector_connections")
    created_by_user = relationship("User", backref="created_connector_connections")
    permissions = relationship(
        "EmployeeConnectorPermission",
        back_populates="connection",
        cascade="all, delete-orphan",
    )
    audit_events = relationship(
        "ConnectorAuditEvent",
        back_populates="connection",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<ConnectorConnection(id={self.id}, type={self.connector_type}, org={self.organization_id}, status={self.status})>"


class EmployeeConnectorPermission(Base):
    """Authorizes an AI Employee to execute a specific capability on a connector connection."""
    __tablename__ = "employee_connector_permissions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    employee_id = Column(
        String(36),
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    connector_connection_id = Column(
        String(36),
        ForeignKey("connector_connections.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    capability = Column(String(100), nullable=False, index=True)  # e.g., google_drive.files.search
    enabled = Column(Boolean, default=True, nullable=False)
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

    __table_args__ = (
        UniqueConstraint(
            "employee_id",
            "connector_connection_id",
            "capability",
            name="uq_emp_conn_cap",
        ),
    )

    # Relationships
    employee = relationship("Employee", backref="connector_permissions")
    connection = relationship("ConnectorConnection", back_populates="permissions")

    def __repr__(self) -> str:
        return f"<EmployeeConnectorPermission(emp={self.employee_id}, conn={self.connector_connection_id}, cap={self.capability}, enabled={self.enabled})>"


class ConnectorAuditEvent(Base):
    """Immutable audit record for all connector operations, health checks, and data queries."""
    __tablename__ = "connector_audit_events"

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
    employee_id = Column(
        String(36),
        ForeignKey("employees.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    connector_connection_id = Column(
        String(36),
        ForeignKey("connector_connections.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    connector_type = Column(String(50), nullable=False, index=True)
    capability = Column(String(100), nullable=False, index=True)
    action = Column(String(50), nullable=False)  # SEARCH, GET, LIST, HEALTH_CHECK, CONNECT, DISCONNECT
    status = Column(String(30), nullable=False)  # SUCCESS, FAILED, BLOCKED, RATE_LIMITED, TIMEOUT
    latency_ms = Column(Float, nullable=True)
    provider_request_id = Column(String(100), nullable=True)
    sanitized_details = Column(JSON, nullable=True, default=dict)  # Safe metadata without plaintext credentials or full secret content
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    # Relationships
    connection = relationship("ConnectorConnection", back_populates="audit_events")

    def __repr__(self) -> str:
        return f"<ConnectorAuditEvent(id={self.id}, org={self.organization_id}, cap={self.capability}, status={self.status})>"


class OAuthState(Base):
    """Ephemeral CSRF-protected state for OAuth2 authorization flows."""
    __tablename__ = "oauth_states"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    organization_id = Column(
        String(36),
        ForeignKey("organizations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id = Column(
        String(36),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    connector_type = Column(String(50), nullable=False)
    state_token = Column(String(128), unique=True, nullable=False, index=True)
    redirect_uri = Column(String(500), nullable=False)
    scopes = Column(JSON, nullable=True, default=list)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    used_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    def __repr__(self) -> str:
        return f"<OAuthState(token={self.state_token[:8]}..., type={self.connector_type}, org={self.organization_id})>"
