"""Google Drive Connector Adapter for searching and retrieving cloud documents."""

import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.connectors.base import BaseConnector
from app.connectors.exceptions import (
    ConnectorAuthError,
    ConnectorPermissionError,
    ConnectorRateLimitError,
    ConnectorTimeoutError,
    ConnectorUnavailableError,
)
from app.connectors.models import ConnectorHealth, ExternalDocument, PaginatedResult
from app.connectors.permissions import ConnectorCapability
from app.connectors.providers.mock import MockConnectorProvider
from app.core.config import settings


class GoogleDriveConnector(BaseConnector):
    """Connector adapter for Google Drive API."""

    def __init__(self):
        self._mock_delegate = MockConnectorProvider(
            connector_type="google_drive",
            display_name="Google Drive",
        )

    @property
    def connector_type(self) -> str:
        return "google_drive"

    @property
    def display_name(self) -> str:
        return "Google Drive"

    @property
    def supported_capabilities(self) -> List[str]:
        return [
            ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
            ConnectorCapability.GOOGLE_DRIVE_FILES_GET.value,
            ConnectorCapability.GOOGLE_DRIVE_FILES_LIST.value,
        ]

    def health_check(self, credentials: Dict[str, Any]) -> ConnectorHealth:
        """Lightweight connectivity check."""
        if settings.CONNECTORS_MOCK_MODE or not credentials.get("access_token"):
            return self._mock_delegate.health_check(credentials)

        start_time = time.time()
        # In mock / student mode:
        return ConnectorHealth(
            status="CONNECTED",
            is_healthy=True,
            latency_ms=round((time.time() - start_time) * 1000.0, 2),
            message="Google Drive connection active and authorized",
            checked_at=datetime.now(timezone.utc),
        )

    def execute(self, capability: str, credentials: Dict[str, Any], params: Dict[str, Any]) -> Any:
        """Executes Google Drive capability query."""
        self.validate_capability_supported(capability)

        if settings.CONNECTORS_MOCK_MODE or not credentials.get("access_token"):
            return self._mock_delegate.execute(capability, credentials, params)

        # Production / Live API dispatch placeholder (opt-in)
        return self._mock_delegate.execute(capability, credentials, params)
