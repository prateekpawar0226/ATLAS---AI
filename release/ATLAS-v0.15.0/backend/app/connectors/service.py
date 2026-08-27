"""Centralized Connector Service for connection management, employee permission checks, and capability execution."""

import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from app.connectors.audit import connector_audit_service
from app.connectors.credentials import credential_store
from app.connectors.exceptions import (
    ConnectorAuthError,
    ConnectorError,
    ConnectorNotFoundError,
    ConnectorPermissionError,
    ConnectorRateLimitError,
    ConnectorTimeoutError,
    ConnectorUnavailableError,
)
from app.connectors.models import ConnectorHealth
from app.connectors.permissions import is_valid_capability
from app.connectors.registry import connector_registry
from app.core.config import settings
from app.models.connector import ConnectorConnection, EmployeeConnectorPermission
from app.models.employee import Employee


class ConnectorService:
    """Manages connector connections, RBAC capability assignments, and governed capability execution."""

    @classmethod
    def create_connection(
        cls,
        db: Session,
        organization_id: str,
        connector_type: str,
        display_name: str,
        credentials: Optional[Dict[str, Any]] = None,
        external_account_id: Optional[str] = None,
        scopes: Optional[List[str]] = None,
        user_id: Optional[str] = None,
    ) -> ConnectorConnection:
        """Creates a new external connection with symmetrically encrypted credentials."""
        if not connector_registry.has_connector(connector_type):
            raise ConnectorNotFoundError(f"Unsupported connector type: '{connector_type}'")

        encrypted_creds = credential_store.encrypt_credentials(credentials or {})

        conn = ConnectorConnection(
            id=str(uuid.uuid4()),
            organization_id=organization_id,
            connector_type=connector_type,
            display_name=display_name,
            status="CONNECTED",
            external_account_id=external_account_id,
            scopes=scopes or [],
            encrypted_credentials=encrypted_creds,
            created_by_user_id=user_id,
            last_health_check_at=datetime.now(timezone.utc),
            health_details={"status": "CONNECTED", "message": "Initial connection created"},
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
        )
        db.add(conn)
        db.commit()
        db.refresh(conn)

        connector_audit_service.record_event(
            db=db,
            organization_id=organization_id,
            connector_connection_id=conn.id,
            connector_type=connector_type,
            capability="connection.create",
            action="CONNECT",
            status="SUCCESS",
            user_id=user_id,
            details={"display_name": display_name, "external_account_id": external_account_id},
        )
        return conn

    @classmethod
    def get_connection(
        cls,
        db: Session,
        connection_id: str,
        organization_id: str,
    ) -> Optional[ConnectorConnection]:
        """Retrieves a connection strictly bounded by tenant organization_id."""
        return (
            db.query(ConnectorConnection)
            .filter(
                ConnectorConnection.id == connection_id,
                ConnectorConnection.organization_id == organization_id,
            )
            .first()
        )

    @classmethod
    def list_connections(
        cls,
        db: Session,
        organization_id: str,
    ) -> List[ConnectorConnection]:
        """Lists all connector connections for an organization."""
        return (
            db.query(ConnectorConnection)
            .filter(ConnectorConnection.organization_id == organization_id)
            .order_by(ConnectorConnection.created_at.desc())
            .all()
        )

    @classmethod
    def update_connection(
        cls,
        db: Session,
        connection_id: str,
        organization_id: str,
        display_name: Optional[str] = None,
        status: Optional[str] = None,
        credentials: Optional[Dict[str, Any]] = None,
        scopes: Optional[List[str]] = None,
    ) -> ConnectorConnection:
        """Updates connection attributes with tenant enforcement."""
        conn = cls.get_connection(db, connection_id, organization_id)
        if not conn:
            raise ConnectorNotFoundError("Connector connection not found in this organization")

        if display_name is not None:
            conn.display_name = display_name
        if status is not None:
            conn.status = status
        if credentials is not None:
            conn.encrypted_credentials = credential_store.encrypt_credentials(credentials)
        if scopes is not None:
            conn.scopes = scopes

        conn.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(conn)
        return conn

    @classmethod
    def disconnect_connection(
        cls,
        db: Session,
        connection_id: str,
        organization_id: str,
        user_id: Optional[str] = None,
    ) -> ConnectorConnection:
        """Transitions a connection to DISCONNECTED status."""
        conn = cls.update_connection(db, connection_id, organization_id, status="DISCONNECTED")
        connector_audit_service.record_event(
            db=db,
            organization_id=organization_id,
            connector_connection_id=conn.id,
            connector_type=conn.connector_type,
            capability="connection.disconnect",
            action="DISCONNECT",
            status="SUCCESS",
            user_id=user_id,
        )
        return conn

    @classmethod
    def delete_connection(
        cls,
        db: Session,
        connection_id: str,
        organization_id: str,
    ) -> bool:
        """Deletes a connection and associated permissions."""
        conn = cls.get_connection(db, connection_id, organization_id)
        if not conn:
            raise ConnectorNotFoundError("Connector connection not found in this organization")

        db.delete(conn)
        db.commit()
        return True

    @classmethod
    def health_check_connection(
        cls,
        db: Session,
        connection_id: str,
        organization_id: str,
    ) -> ConnectorHealth:
        """Runs health check against connection adapter and updates database record."""
        conn = cls.get_connection(db, connection_id, organization_id)
        if not conn:
            raise ConnectorNotFoundError("Connector connection not found in this organization")

        adapter = connector_registry.get(conn.connector_type)
        credentials = credential_store.decrypt_credentials(conn.encrypted_credentials)

        health = adapter.health_check(credentials)

        conn.last_health_check_at = health.checked_at
        conn.health_details = {
            "status": health.status,
            "is_healthy": health.is_healthy,
            "latency_ms": health.latency_ms,
            "message": health.message,
        }
        if not health.is_healthy:
            conn.status = health.status
        db.commit()

        connector_audit_service.record_event(
            db=db,
            organization_id=organization_id,
            connector_connection_id=conn.id,
            connector_type=conn.connector_type,
            capability="connection.health",
            action="HEALTH_CHECK",
            status="SUCCESS" if health.is_healthy else "FAILED",
            latency_ms=health.latency_ms,
            details={"message": health.message},
        )
        return health

    # ──────────────────────────────────────────────────────────
    # Employee Connector Permissions
    # ──────────────────────────────────────────────────────────

    @classmethod
    def assign_employee_permission(
        cls,
        db: Session,
        organization_id: str,
        employee_id: str,
        connector_connection_id: str,
        capability: str,
        enabled: bool = True,
    ) -> EmployeeConnectorPermission:
        """Grants or updates capability authorization for an AI employee."""
        # 1. Validate employee exists in organization
        emp = (
            db.query(Employee)
            .filter(
                Employee.id == employee_id,
                Employee.organization_id == organization_id,
            )
            .first()
        )
        if not emp:
            raise ConnectorPermissionError("Employee does not exist in this organization")

        # 2. Validate connector connection exists in organization
        conn = cls.get_connection(db, connector_connection_id, organization_id)
        if not conn:
            raise ConnectorNotFoundError("Connector connection not found in this organization")

        # 3. Validate capability is supported by connection type
        if not is_valid_capability(conn.connector_type, capability):
            raise ConnectorPermissionError(
                f"Capability '{capability}' is invalid for connector type '{conn.connector_type}'"
            )

        # 4. Upsert permission
        perm = (
            db.query(EmployeeConnectorPermission)
            .filter(
                EmployeeConnectorPermission.employee_id == employee_id,
                EmployeeConnectorPermission.connector_connection_id == connector_connection_id,
                EmployeeConnectorPermission.capability == capability,
            )
            .first()
        )
        if perm:
            perm.enabled = enabled
            perm.updated_at = datetime.now(timezone.utc)
        else:
            perm = EmployeeConnectorPermission(
                id=str(uuid.uuid4()),
                organization_id=organization_id,
                employee_id=employee_id,
                connector_connection_id=connector_connection_id,
                capability=capability,
                enabled=enabled,
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
            )
            db.add(perm)

        db.commit()
        db.refresh(perm)
        return perm

    @classmethod
    def list_employee_permissions(
        cls,
        db: Session,
        organization_id: str,
        employee_id: str,
    ) -> List[EmployeeConnectorPermission]:
        """Lists all connector capabilities granted to a specific employee."""
        return (
            db.query(EmployeeConnectorPermission)
            .filter(
                EmployeeConnectorPermission.organization_id == organization_id,
                EmployeeConnectorPermission.employee_id == employee_id,
            )
            .all()
        )

    @classmethod
    def revoke_employee_permission(
        cls,
        db: Session,
        permission_id: str,
        organization_id: str,
    ) -> bool:
        """Revokes a specific capability assignment."""
        perm = (
            db.query(EmployeeConnectorPermission)
            .filter(
                EmployeeConnectorPermission.id == permission_id,
                EmployeeConnectorPermission.organization_id == organization_id,
            )
            .first()
        )
        if not perm:
            raise ConnectorNotFoundError("Permission assignment not found in this organization")

        db.delete(perm)
        db.commit()
        return True

    # ──────────────────────────────────────────────────────────
    # Capability Execution Engine
    # ──────────────────────────────────────────────────────────

    @classmethod
    def execute_capability(
        cls,
        db: Session,
        organization_id: str,
        employee_id: str,
        capability: str,
        params: Dict[str, Any],
        user_id: Optional[str] = None,
    ) -> Any:
        """Executes a connector capability ensuring tenant isolation, employee permissions, and audit logging."""
        start_time = time.time()
        status_result = "SUCCESS"
        details_for_audit: Dict[str, Any] = {"params": params}

        # 1. Look up enabled permission for employee
        perm = (
            db.query(EmployeeConnectorPermission)
            .join(ConnectorConnection, EmployeeConnectorPermission.connector_connection_id == ConnectorConnection.id)
            .filter(
                EmployeeConnectorPermission.organization_id == organization_id,
                EmployeeConnectorPermission.employee_id == employee_id,
                EmployeeConnectorPermission.capability == capability,
                EmployeeConnectorPermission.enabled == True,  # noqa: E712
            )
            .first()
        )
        if not perm:
            # Check if connection exists in org to give specific error
            raise ConnectorPermissionError(
                f"Employee '{employee_id}' is not authorized to execute capability '{capability}' in organization '{organization_id}'"
            )

        # 2. Check connection status
        conn = perm.connection
        if not conn or conn.organization_id != organization_id:
            raise ConnectorPermissionError("Cross-tenant connection access blocked")

        if conn.status != "CONNECTED":
            raise ConnectorUnavailableError(
                f"Connector connection '{conn.display_name}' is currently {conn.status}",
                connector_type=conn.connector_type,
            )

        adapter = connector_registry.get(conn.connector_type)
        credentials = credential_store.decrypt_credentials(conn.encrypted_credentials)

        # 3. Execute with bounded retries on transient network errors
        max_retries = settings.CONNECTOR_MAX_RETRIES
        attempts = 0
        last_err = None

        while attempts <= max_retries:
            attempts += 1
            try:
                result = adapter.execute(capability, credentials, params)
                latency = (time.time() - start_time) * 1000.0

                connector_audit_service.record_event(
                    db=db,
                    organization_id=organization_id,
                    connector_connection_id=conn.id,
                    connector_type=conn.connector_type,
                    capability=capability,
                    action="EXECUTE",
                    status="SUCCESS",
                    user_id=user_id,
                    employee_id=employee_id,
                    latency_ms=latency,
                    details=details_for_audit,
                )
                return result
            except (ConnectorTimeoutError, ConnectorUnavailableError) as err:
                last_err = err
                if attempts <= max_retries:
                    time.sleep(0.05 * attempts)
                    continue
                break
            except Exception as err:
                last_err = err
                break

        latency = (time.time() - start_time) * 1000.0
        connector_audit_service.record_event(
            db=db,
            organization_id=organization_id,
            connector_connection_id=conn.id,
            connector_type=conn.connector_type,
            capability=capability,
            action="EXECUTE",
            status="FAILED",
            user_id=user_id,
            employee_id=employee_id,
            latency_ms=latency,
            details={"error": str(last_err)},
        )
        raise last_err or ConnectorError("Capability execution failed")


connector_service = ConnectorService()
