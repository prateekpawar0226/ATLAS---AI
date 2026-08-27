"""Connector Audit Trail logging service with automatic secret scrubbing."""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from sqlalchemy.orm import Session
from app.models.connector import ConnectorAuditEvent


class ConnectorAuditService:
    """Records immutable audit trail entries for connector actions and data requests."""

    _SENSITIVE_KEY_SUBSTRINGS = (
        "token",
        "secret",
        "password",
        "credential",
        "authorization",
        "key",
        "bearer",
    )

    @classmethod
    def sanitize_metadata(cls, details: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Deeply sanitizes a metadata dictionary to strip credential patterns."""
        if not details:
            return {}

        sanitized: Dict[str, Any] = {}
        for k, v in details.items():
            key_lower = str(k).lower()
            if any(sub in key_lower for sub in cls._SENSITIVE_KEY_SUBSTRINGS):
                sanitized[k] = "[REDACTED]"
            elif isinstance(v, dict):
                sanitized[k] = cls.sanitize_metadata(v)
            elif isinstance(v, str) and len(v) > 2000:
                sanitized[k] = v[:2000] + "... [TRUNCATED]"
            else:
                sanitized[k] = v
        return sanitized

    @classmethod
    def record_event(
        cls,
        db: Session,
        organization_id: str,
        connector_connection_id: str,
        connector_type: str,
        capability: str,
        action: str,
        status: str,
        user_id: Optional[str] = None,
        employee_id: Optional[str] = None,
        latency_ms: Optional[float] = None,
        provider_request_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> ConnectorAuditEvent:
        """Records an immutable audit event."""
        sanitized_details = cls.sanitize_metadata(details)

        event = ConnectorAuditEvent(
            id=str(uuid.uuid4()),
            organization_id=organization_id,
            user_id=user_id,
            employee_id=employee_id,
            connector_connection_id=connector_connection_id,
            connector_type=connector_type,
            capability=capability,
            action=action,
            status=status,
            latency_ms=round(latency_ms, 2) if latency_ms is not None else None,
            provider_request_id=provider_request_id,
            sanitized_details=sanitized_details,
            created_at=datetime.now(timezone.utc),
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return event

    @classmethod
    def list_events(
        cls,
        db: Session,
        organization_id: str,
        connector_connection_id: Optional[str] = None,
        connector_type: Optional[str] = None,
        limit: int = 50,
    ) -> list[ConnectorAuditEvent]:
        """Lists audit events scoped to an organization."""
        query = db.query(ConnectorAuditEvent).filter(ConnectorAuditEvent.organization_id == organization_id)
        if connector_connection_id:
            query = query.filter(ConnectorAuditEvent.connector_connection_id == connector_connection_id)
        if connector_type:
            query = query.filter(ConnectorAuditEvent.connector_type == connector_type)
        return query.order_by(ConnectorAuditEvent.created_at.desc()).limit(limit).all()


connector_audit_service = ConnectorAuditService()
