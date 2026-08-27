"""Abstract base class definition for all ATLAS Connector adapters."""

import time
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from app.connectors.exceptions import (
    ConnectorAuthError,
    ConnectorError,
    ConnectorPermissionError,
    ConnectorRateLimitError,
    ConnectorTimeoutError,
    ConnectorUnavailableError,
)
from app.connectors.models import ConnectorHealth


class BaseConnector(ABC):
    """Abstract interface defining standard connector lifecycle and capability execution."""

    @property
    @abstractmethod
    def connector_type(self) -> str:
        """Returns the unique identifier string for this connector type."""
        pass

    @property
    @abstractmethod
    def display_name(self) -> str:
        """Returns human-readable name of the external service."""
        pass

    @property
    @abstractmethod
    def supported_capabilities(self) -> List[str]:
        """Returns list of capabilities supported by this adapter."""
        pass

    def list_capabilities(self) -> List[str]:
        """Returns the capabilities supported by this connector."""
        return self.supported_capabilities

    @abstractmethod
    def health_check(self, credentials: Dict[str, Any]) -> ConnectorHealth:
        """Executes a lightweight connectivity and authorization check against the provider."""
        pass

    @abstractmethod
    def execute(self, capability: str, credentials: Dict[str, Any], params: Dict[str, Any]) -> Any:
        """Executes the requested capability with sanitized input parameters."""
        pass

    def validate_capability_supported(self, capability: str) -> None:
        """Ensures that the requested capability is supported by this adapter."""
        if capability not in self.supported_capabilities:
            raise ConnectorPermissionError(
                f"Capability '{capability}' is not supported by connector type '{self.connector_type}'",
                connector_type=self.connector_type,
            )
