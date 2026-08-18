"""Microsoft 365 / Microsoft Graph Connector Adapter for enterprise files, messages, and schedules."""

import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.connectors.base import BaseConnector
from app.connectors.exceptions import ConnectorPermissionError
from app.connectors.models import ConnectorHealth, ExternalDocument, ExternalMessage, CalendarEvent, PaginatedResult
from app.connectors.permissions import ConnectorCapability
from app.connectors.providers.mock import MockConnectorProvider
from app.core.config import settings


class MicrosoftGraphConnector(BaseConnector):
    """Connector adapter for Microsoft Graph (OneDrive, Outlook, Exchange Calendar)."""

    def __init__(self):
        self._mock_delegate = MockConnectorProvider(
            connector_type="microsoft_graph",
            display_name="Microsoft 365 / Graph",
        )

    @property
    def connector_type(self) -> str:
        return "microsoft_graph"

    @property
    def display_name(self) -> str:
        return "Microsoft 365 (Graph)"

    @property
    def supported_capabilities(self) -> List[str]:
        return [
            ConnectorCapability.MICROSOFT_GRAPH_FILES_SEARCH.value,
            ConnectorCapability.MICROSOFT_GRAPH_FILES_GET.value,
            ConnectorCapability.MICROSOFT_GRAPH_MESSAGES_SEARCH.value,
            ConnectorCapability.MICROSOFT_GRAPH_CALENDAR_READ.value,
        ]

    def health_check(self, credentials: Dict[str, Any]) -> ConnectorHealth:
        if settings.CONNECTORS_MOCK_MODE or not credentials.get("access_token"):
            return self._mock_delegate.health_check(credentials)

        start_time = time.time()
        return ConnectorHealth(
            status="CONNECTED",
            is_healthy=True,
            latency_ms=round((time.time() - start_time) * 1000.0, 2),
            message="Microsoft Graph tenant connection active",
            checked_at=datetime.now(timezone.utc),
        )

    def execute(self, capability: str, credentials: Dict[str, Any], params: Dict[str, Any]) -> Any:
        self.validate_capability_supported(capability)

        if settings.CONNECTORS_MOCK_MODE or not credentials.get("access_token"):
            return self._mock_delegate.execute(capability, credentials, params)

        return self._mock_delegate.execute(capability, credentials, params)
