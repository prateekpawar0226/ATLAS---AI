import secrets
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session
from app.auth.dependencies import get_current_org_context, get_current_user
from app.connectors.audit import connector_audit_service
from app.connectors.exceptions import (
    ConnectorAuthError,
    ConnectorError,
    ConnectorNotFoundError,
    ConnectorPermissionError,
)
from app.connectors.oauth import oauth_state_manager
from app.connectors.permissions import get_capabilities_for_type
from app.connectors.registry import connector_registry
from app.connectors.service import connector_service
from app.core.config import settings
from app.db.session import get_db
from app.models.employee import Employee
from app.models.connector import EmployeeConnectorPermission
from app.models.membership import Membership
from app.models.user import User
from app.schemas.connector import (
    ConnectorAuditEventResponse,
    ConnectorAuditListResponse,
    ConnectorCatalogItem,
    ConnectorCatalogResponse,
    ConnectorConnectionCreate,
    ConnectorConnectionListResponse,
    ConnectorConnectionResponse,
    ConnectorConnectionUpdate,
    EmployeeConnectorPermissionCreate,
    EmployeeConnectorPermissionListResponse,
    EmployeeConnectorPermissionResponse,
    EmployeeConnectorPermissionUpdate,
    OAuthStartResponse,
)

router = APIRouter(tags=["Connectors"])


def _verify_org_membership(db: Session, org_id: str, user_id: str, required_roles: Optional[List[str]] = None) -> Membership:
    """Helper ensuring user is a member of the organization with sufficient role."""
    mem = (
        db.query(Membership)
        .filter(Membership.organization_id == org_id, Membership.user_id == user_id, Membership.status == "ACTIVE")
        .first()
    )
    if not mem:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User does not have active membership in this organization",
        )
    if required_roles and mem.role not in required_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Operation requires one of roles: {required_roles} (current role: {mem.role})",
        )
    return mem


# ──────────────────────────────────────────────────────────
# Connector Discovery Catalog
# ──────────────────────────────────────────────────────────

@router.get("/connectors", response_model=ConnectorCatalogResponse)
def list_available_connectors() -> ConnectorCatalogResponse:
    """Lists all available enterprise connector types in the system registry."""
    items = [
        ConnectorCatalogItem(
            connector_type=c["connector_type"],
            display_name=c["display_name"],
            capabilities=c["capabilities"],
        )
        for c in connector_registry.list_connectors()
    ]
    return ConnectorCatalogResponse(items=items, total=len(items))


@router.get("/connectors/{connector_type}", response_model=ConnectorCatalogItem)
def get_connector_metadata(connector_type: str) -> ConnectorCatalogItem:
    """Returns metadata for a specific connector type."""
    if not connector_registry.has_connector(connector_type):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Connector type '{connector_type}' not found")
    c = connector_registry.get(connector_type)
    return ConnectorCatalogItem(
        connector_type=c.connector_type,
        display_name=c.display_name,
        capabilities=c.supported_capabilities,
    )


@router.get("/connectors/{connector_type}/capabilities", response_model=List[str])
def list_connector_capabilities(connector_type: str) -> List[str]:
    """Lists supported capabilities for a specific connector type."""
    if not connector_registry.has_connector(connector_type):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Connector type '{connector_type}' not found")
    return get_capabilities_for_type(connector_type)


# ──────────────────────────────────────────────────────────
# Organization Connector Connections
# ──────────────────────────────────────────────────────────

@router.get("/organizations/{org_id}/connectors", response_model=ConnectorConnectionListResponse)
def list_organization_connectors(
    org_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConnectorConnectionListResponse:
    """Lists all configured connector connections for an organization (credentials omitted)."""
    _verify_org_membership(db, org_id, current_user.id)
    connections = connector_service.list_connections(db=db, organization_id=org_id)
    items = [ConnectorConnectionResponse.model_validate(c) for c in connections]
    return ConnectorConnectionListResponse(items=items, total=len(items))


@router.post("/organizations/{org_id}/connectors", response_model=ConnectorConnectionResponse, status_code=status.HTTP_201_CREATED)
def create_organization_connector(
    org_id: str,
    payload: ConnectorConnectionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConnectorConnectionResponse:
    """Provisions a new external connector connection with encrypted credentials (requires OWNER or ADMIN)."""
    _verify_org_membership(db, org_id, current_user.id, required_roles=["OWNER", "ADMIN"])

    try:
        conn = connector_service.create_connection(
            db=db,
            organization_id=org_id,
            connector_type=payload.connector_type,
            display_name=payload.display_name,
            credentials=payload.credentials,
            external_account_id=payload.external_account_id,
            scopes=payload.scopes,
            user_id=current_user.id,
        )
        return ConnectorConnectionResponse.model_validate(conn)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/organizations/{org_id}/connectors/audit", response_model=ConnectorAuditListResponse)
def list_connector_audit_logs(
    org_id: str,
    conn_id: Optional[str] = Query(None),
    connector_type: Optional[str] = Query(None),
    limit: int = Query(50, le=200),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConnectorAuditListResponse:
    """Retrieves sanitized audit logs for connector operations in an organization."""
    _verify_org_membership(db, org_id, current_user.id)
    events = connector_audit_service.list_events(
        db=db,
        organization_id=org_id,
        connector_connection_id=conn_id,
        connector_type=connector_type,
        limit=limit,
    )
    items = [ConnectorAuditEventResponse.model_validate(e) for e in events]
    return ConnectorAuditListResponse(items=items, total=len(items))


@router.get("/organizations/{org_id}/connectors/{conn_id}", response_model=ConnectorConnectionResponse)
def get_connector_connection(
    org_id: str,
    conn_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConnectorConnectionResponse:
    """Retrieves connection details strictly enforcing tenant isolation."""
    _verify_org_membership(db, org_id, current_user.id)
    conn = connector_service.get_connection(db=db, connection_id=conn_id, organization_id=org_id)
    if not conn:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Connector connection not found in this organization")
    return ConnectorConnectionResponse.model_validate(conn)


@router.patch("/organizations/{org_id}/connectors/{conn_id}", response_model=ConnectorConnectionResponse)
def update_connector_connection(
    org_id: str,
    conn_id: str,
    payload: ConnectorConnectionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConnectorConnectionResponse:
    """Updates connection display name or credentials (requires OWNER or ADMIN)."""
    _verify_org_membership(db, org_id, current_user.id, required_roles=["OWNER", "ADMIN"])
    try:
        conn = connector_service.update_connection(
            db=db,
            connection_id=conn_id,
            organization_id=org_id,
            display_name=payload.display_name,
            status=payload.status,
            credentials=payload.credentials,
            scopes=payload.scopes,
        )
        return ConnectorConnectionResponse.model_validate(conn)
    except ConnectorNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/organizations/{org_id}/connectors/{conn_id}/disconnect", response_model=ConnectorConnectionResponse)
def disconnect_connector(
    org_id: str,
    conn_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConnectorConnectionResponse:
    """Disconnects an active connector connection (requires OWNER or ADMIN)."""
    _verify_org_membership(db, org_id, current_user.id, required_roles=["OWNER", "ADMIN"])
    try:
        conn = connector_service.disconnect_connection(
            db=db,
            connection_id=conn_id,
            organization_id=org_id,
            user_id=current_user.id,
        )
        return ConnectorConnectionResponse.model_validate(conn)
    except ConnectorNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/organizations/{org_id}/connectors/{conn_id}/health", response_model=dict)
def run_connector_health_check(
    org_id: str,
    conn_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Executes a lightweight health check against the connection adapter."""
    _verify_org_membership(db, org_id, current_user.id)
    try:
        health = connector_service.health_check_connection(
            db=db,
            connection_id=conn_id,
            organization_id=org_id,
        )
        return {
            "status": health.status,
            "is_healthy": health.is_healthy,
            "latency_ms": health.latency_ms,
            "message": health.message,
            "checked_at": health.checked_at.isoformat(),
        }
    except ConnectorNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/organizations/{org_id}/connectors/{conn_id}", status_code=status.HTTP_200_OK)
def delete_connector_connection(
    org_id: str,
    conn_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Deletes a connection and associated permissions (requires OWNER or ADMIN)."""
    _verify_org_membership(db, org_id, current_user.id, required_roles=["OWNER", "ADMIN"])
    try:
        deleted = connector_service.delete_connection(
            db=db,
            connection_id=conn_id,
            organization_id=org_id,
        )
        return {"message": "Connector connection deleted", "deleted": deleted}
    except ConnectorNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))



# ──────────────────────────────────────────────────────────
# OAuth2 Flow Endpoints
# ──────────────────────────────────────────────────────────

@router.get("/connectors/{connector_type}/oauth/start", response_model=OAuthStartResponse)
def start_oauth_flow(
    connector_type: str,
    org_id: str = Query(...),
    redirect_uri: Optional[str] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OAuthStartResponse:
    """Generates an OAuth authorization initiation URL with anti-CSRF state token."""
    _verify_org_membership(db, org_id, current_user.id, required_roles=["OWNER", "ADMIN"])
    if not connector_registry.has_connector(connector_type):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Connector type '{connector_type}' not found")

    target_redirect = redirect_uri or f"{settings.OAUTH_REDIRECT_BASE_URL}/{connector_type}/oauth/callback"
    oauth_state = oauth_state_manager.create_state(
        db=db,
        organization_id=org_id,
        user_id=current_user.id,
        connector_type=connector_type,
        redirect_uri=target_redirect,
    )

    auth_url = f"https://auth.mock.provider/{connector_type}?state={oauth_state.state_token}&redirect_uri={target_redirect}"
    return OAuthStartResponse(
        auth_url=auth_url,
        state_token=oauth_state.state_token,
        connector_type=connector_type,
    )


@router.get("/connectors/{connector_type}/oauth/callback", response_model=ConnectorConnectionResponse)
def handle_oauth_callback(
    connector_type: str,
    code: str = Query(...),
    state: str = Query(...),
    redirect_uri: Optional[str] = Query(None),
    db: Session = Depends(get_db),
) -> ConnectorConnectionResponse:
    """Consumes OAuth callback, validates state token and redirect URI, and stores encrypted credentials."""
    try:
        oauth_state = oauth_state_manager.validate_and_consume_state(
            db=db,
            state_token=state,
            expected_connector_type=connector_type,
            expected_redirect_uri=redirect_uri,
        )

        mock_creds = {
            "access_token": f"mock_token_{connector_type}_{secrets.token_hex(8)}",
            "refresh_token": f"mock_refresh_{secrets.token_hex(16)}",
            "expires_in": 3600,
        }

        conn = connector_service.create_connection(
            db=db,
            organization_id=oauth_state.organization_id,
            connector_type=connector_type,
            display_name=f"{connector_type.capitalize()} Workspace",
            credentials=mock_creds,
            external_account_id=f"user@{connector_type}.local",
            user_id=oauth_state.user_id,
        )
        return ConnectorConnectionResponse.model_validate(conn)
    except ConnectorAuthError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


# ──────────────────────────────────────────────────────────
# Employee Connector Permissions
# ──────────────────────────────────────────────────────────

@router.get("/employees/{emp_id}/connectors", response_model=EmployeeConnectorPermissionListResponse)
def list_employee_connector_permissions(
    emp_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EmployeeConnectorPermissionListResponse:
    """Lists all capability permissions assigned to an AI employee."""
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    org_id = emp.organization_id or "default-org"
    _verify_org_membership(db, org_id, current_user.id)

    perms = connector_service.list_employee_permissions(db=db, organization_id=org_id, employee_id=emp_id)
    items = [EmployeeConnectorPermissionResponse.model_validate(p) for p in perms]
    return EmployeeConnectorPermissionListResponse(items=items, total=len(items))


@router.post("/employees/{emp_id}/connectors", response_model=EmployeeConnectorPermissionResponse, status_code=status.HTTP_201_CREATED)
def assign_employee_connector_permission(
    emp_id: str,
    payload: EmployeeConnectorPermissionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EmployeeConnectorPermissionResponse:
    """Assigns or updates a connector capability authorization for an AI employee (requires OWNER or ADMIN)."""
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    org_id = emp.organization_id or "default-org"
    _verify_org_membership(db, org_id, current_user.id, required_roles=["OWNER", "ADMIN"])

    try:
        perm = connector_service.assign_employee_permission(
            db=db,
            organization_id=org_id,
            employee_id=emp_id,
            connector_connection_id=payload.connector_connection_id,
            capability=payload.capability,
            enabled=payload.enabled,
        )
        return EmployeeConnectorPermissionResponse.model_validate(perm)
    except (ConnectorPermissionError, ConnectorNotFoundError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/employees/{emp_id}/connectors/{perm_id}", response_model=EmployeeConnectorPermissionResponse)
def update_employee_connector_permission(
    emp_id: str,
    perm_id: str,
    payload: EmployeeConnectorPermissionUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EmployeeConnectorPermissionResponse:
    """Enables or disables an employee's assigned capability (requires OWNER or ADMIN)."""
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    org_id = emp.organization_id or "default-org"
    _verify_org_membership(db, org_id, current_user.id, required_roles=["OWNER", "ADMIN"])

    perm = (
        db.query(EmployeeConnectorPermission)
        .filter(
            EmployeeConnectorPermission.id == perm_id,
            EmployeeConnectorPermission.employee_id == emp_id,
            EmployeeConnectorPermission.organization_id == org_id,
        )
        .first()
    )
    if not perm:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Permission not found")

    perm.enabled = payload.enabled
    db.commit()
    db.refresh(perm)
    return EmployeeConnectorPermissionResponse.model_validate(perm)


@router.delete("/employees/{emp_id}/connectors/{perm_id}", status_code=status.HTTP_200_OK)
def revoke_employee_connector_permission(
    emp_id: str,
    perm_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Revokes a capability assignment from an employee (requires OWNER or ADMIN)."""
    emp = db.query(Employee).filter(Employee.id == emp_id).first()
    if not emp:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

    org_id = emp.organization_id or "default-org"
    _verify_org_membership(db, org_id, current_user.id, required_roles=["OWNER", "ADMIN"])

    try:
        deleted = connector_service.revoke_employee_permission(
            db=db,
            permission_id=perm_id,
            organization_id=org_id,
        )
        return {"message": "Permission revoked", "revoked": deleted}
    except ConnectorNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
