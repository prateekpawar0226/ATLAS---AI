"""Centralized Connector Registry for discovering and managing connector types."""

from typing import Any, Dict, List, Type, Union
from app.connectors.base import BaseConnector
from app.connectors.exceptions import ConnectorNotFoundError


class ConnectorRegistry:
    """Registry maintaining available connector type implementations without holding credentials."""

    def __init__(self):
        self._connectors: Dict[str, BaseConnector] = {}

    def register(self, connector_inst_or_cls: BaseConnector | Type[BaseConnector]) -> None:
        """Registers a connector instance or class with duplicate prevention."""
        instance = connector_inst_or_cls() if isinstance(connector_inst_or_cls, type) else connector_inst_or_cls
        ctype = instance.connector_type

        if ctype in self._connectors:
            raise ValueError(f"Connector type '{ctype}' is already registered in ConnectorRegistry")

        self._connectors[ctype] = instance

    def get(self, connector_type: str) -> BaseConnector:
        """Retrieves a registered connector adapter by type."""
        if connector_type not in self._connectors:
            raise ConnectorNotFoundError(
                f"Connector type '{connector_type}' is not registered",
                connector_type=connector_type,
            )
        return self._connectors[connector_type]

    def has_connector(self, connector_type: str) -> bool:
        """Checks whether a connector type is registered."""
        return connector_type in self._connectors

    def list_connectors(self) -> List[Dict[str, Any]]:
        """Returns metadata for all registered connector adapters."""
        return [
            {
                "connector_type": c.connector_type,
                "display_name": c.display_name,
                "capabilities": c.supported_capabilities,
            }
            for c in self._connectors.values()
        ]

    def clear(self) -> None:
        """Clears all registered connectors (useful for test resets)."""
        self._connectors.clear()


# Global Singleton Registry
connector_registry = ConnectorRegistry()
