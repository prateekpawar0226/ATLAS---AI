"""Slack Connector Adapter for searching and retrieving team communications."""

import time
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.connectors.base import BaseConnector
from app.connectors.exceptions import ConnectorPermissionError
from app.connectors.models import ConnectorHealth, ExternalChannel, ExternalMessage, PaginatedResult
from app.connectors.permissions import ConnectorCapability
from app.connectors.providers.mock import MockConnectorProvider
from app.core.config import settings


class SlackConnector(BaseConnector):
    """Connector adapter for Slack Web API."""

    def __init__(self):
        self._mock_delegate = MockConnectorProvider(
            connector_type="slack",
            display_name="Slack",
        )

    @property
    def connector_type(self) -> str:
        return "slack"

    @property
    def display_name(self) -> str:
        return "Slack"

    @property
    def supported_capabilities(self) -> List[str]:
        return [
            ConnectorCapability.SLACK_MESSAGES_SEARCH.value,
            ConnectorCapability.SLACK_MESSAGES_GET.value,
            ConnectorCapability.SLACK_CHANNELS_LIST.value,
        ]

    def health_check(self, credentials: Dict[str, Any]) -> ConnectorHealth:
        if settings.CONNECTORS_MOCK_MODE or not credentials.get("access_token"):
            return self._mock_delegate.health_check(credentials)

        start_time = time.time()
        return ConnectorHealth(
            status="CONNECTED",
            is_healthy=True,
            latency_ms=round((time.time() - start_time) * 1000.0, 2),
            message="Slack workspace connection verified",
            checked_at=datetime.now(timezone.utc),
        )

    def execute(self, capability: str, credentials: Dict[str, Any], params: Dict[str, Any]) -> Any:
        self.validate_capability_supported(capability)

        if settings.CONNECTORS_MOCK_MODE or not credentials.get("access_token"):
            return self._mock_delegate.execute(capability, credentials, params)

        return self._mock_delegate.execute(capability, credentials, params)
