"""Pydantic schemas for Enterprise Connectors, Connections, Employee Permissions, and Audit Logs."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class ConnectorCatalogItem(BaseModel):
    """Metadata describing a supported connector type."""
    connector_type: str
    display_name: str
    capabilities: List[str]


class ConnectorCatalogResponse(BaseModel):
    """List of available connector types."""
    items: List[ConnectorCatalogItem]
    total: int


class ConnectorConnectionCreate(BaseModel):
    """Payload for registering or provisioning an external connector connection."""
    connector_type: str = Field(..., min_length=1, max_length=50)
    display_name: str = Field(..., min_length=1, max_length=100)
    credentials: Optional[Dict[str, Any]] = Field(default_factory=dict)
    external_account_id: Optional[str] = Field(None, max_length=100)
    scopes: Optional[List[str]] = Field(default_factory=list)


class ConnectorConnectionUpdate(BaseModel):
    """Payload for modifying connection settings or updating credentials."""
    display_name: Optional[str] = Field(None, min_length=1, max_length=100)
    status: Optional[str] = Field(None, pattern="^(CONNECTED|DISCONNECTED|ERROR|REVOKED|PENDING)$")
    credentials: Optional[Dict[str, Any]] = None
    scopes: Optional[List[str]] = None


class ConnectorConnectionResponse(BaseModel):
    """Safe public representation of a connector connection (credentials omitted)."""
    id: str
    organization_id: str
    connector_type: str
    display_name: str
    status: str
    external_account_id: Optional[str] = None
    scopes: List[str] = Field(default_factory=list)
    last_health_check_at: Optional[datetime] = None
    health_details: Optional[Dict[str, Any]] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConnectorConnectionListResponse(BaseModel):
    """List of connections within an organization."""
    items: List[ConnectorConnectionResponse]
    total: int


class EmployeeConnectorPermissionCreate(BaseModel):
    """Payload for assigning a capability permission to an AI employee."""
    connector_connection_id: str
    capability: str
    enabled: bool = True


class EmployeeConnectorPermissionUpdate(BaseModel):
    """Payload for enabling or disabling an assigned capability."""
    enabled: bool


class EmployeeConnectorPermissionResponse(BaseModel):
    """Representation of an employee capability assignment."""
    id: str
    organization_id: str
    employee_id: str
    connector_connection_id: str
    capability: str
    enabled: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EmployeeConnectorPermissionListResponse(BaseModel):
    """List of capability assignments for an employee."""
    items: List[EmployeeConnectorPermissionResponse]
    total: int


class ConnectorAuditEventResponse(BaseModel):
    """Sanitized audit log event for connector actions."""
    id: str
    organization_id: str
    user_id: Optional[str] = None
    employee_id: Optional[str] = None
    connector_connection_id: str
    connector_type: str
    capability: str
    action: str
    status: str
    latency_ms: Optional[float] = None
    provider_request_id: Optional[str] = None
    sanitized_details: Optional[Dict[str, Any]] = Field(default_factory=dict)
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ConnectorAuditListResponse(BaseModel):
    """List of connector audit events."""
    items: List[ConnectorAuditEventResponse]
    total: int


class OAuthStartResponse(BaseModel):
    """OAuth initiation URL and anti-CSRF state token."""
    auth_url: str
    state_token: str
    connector_type: str
