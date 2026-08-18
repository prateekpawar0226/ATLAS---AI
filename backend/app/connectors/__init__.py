"""Enterprise Integrations and Secure Connector Framework for ATLAS."""

from app.connectors.base import BaseConnector
from app.connectors.exceptions import (
    ConnectorAuthError,
    ConnectorError,
    ConnectorNotFoundError,
    ConnectorPermissionError,
    ConnectorRateLimitError,
    ConnectorTimeoutError,
    ConnectorUnavailableError,
)
from app.connectors.models import (
    CalendarEvent,
    CalendarListEntry,
    ConnectorHealth,
    ExternalChannel,
    ExternalDocument,
    ExternalMessage,
    PaginatedResult,
    PaginationParams,
)
from app.connectors.permissions import (
    CONNECTOR_TYPE_CAPABILITIES,
    ConnectorCapability,
    get_capabilities_for_type,
    is_valid_capability,
)
from app.connectors.providers.calendar import CalendarConnector
from app.connectors.providers.google_drive import GoogleDriveConnector
from app.connectors.providers.microsoft_graph import MicrosoftGraphConnector
from app.connectors.providers.mock import MockConnectorProvider
from app.connectors.providers.slack import SlackConnector
from app.connectors.registry import ConnectorRegistry, connector_registry
from app.connectors.service import ConnectorService, connector_service
from app.connectors.credentials import CredentialStore, credential_store
from app.connectors.audit import ConnectorAuditService, connector_audit_service
from app.connectors.oauth import OAuthStateManager, oauth_state_manager


def _register_default_connectors() -> None:
    """Registers standard connector adapters in the global registry."""
    if not connector_registry.has_connector("google_drive"):
        connector_registry.register(GoogleDriveConnector())
    if not connector_registry.has_connector("slack"):
        connector_registry.register(SlackConnector())
    if not connector_registry.has_connector("microsoft_graph"):
        connector_registry.register(MicrosoftGraphConnector())
    if not connector_registry.has_connector("calendar"):
        connector_registry.register(CalendarConnector())


_register_default_connectors()

__all__ = [
    "BaseConnector",
    "ConnectorError",
    "ConnectorAuthError",
    "ConnectorPermissionError",
    "ConnectorNotFoundError",
    "ConnectorTimeoutError",
    "ConnectorRateLimitError",
    "ConnectorUnavailableError",
    "ExternalDocument",
    "ExternalMessage",
    "ExternalChannel",
    "CalendarEvent",
    "CalendarListEntry",
    "ConnectorHealth",
    "PaginationParams",
    "PaginatedResult",
    "ConnectorCapability",
    "CONNECTOR_TYPE_CAPABILITIES",
    "get_capabilities_for_type",
    "is_valid_capability",
    "ConnectorRegistry",
    "connector_registry",
    "ConnectorService",
    "connector_service",
    "CredentialStore",
    "credential_store",
    "ConnectorAuditService",
    "connector_audit_service",
    "OAuthStateManager",
    "oauth_state_manager",
    "MockConnectorProvider",
    "GoogleDriveConnector",
    "SlackConnector",
    "MicrosoftGraphConnector",
    "CalendarConnector",
]
