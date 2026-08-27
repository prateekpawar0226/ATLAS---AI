"""Capability-based permissions and metadata definitions for Enterprise Connectors."""

from enum import Enum
from typing import Dict, List, Set


class ConnectorCapability(str, Enum):
    """Strongly-typed enumeration of all supported connector capabilities."""
    # Google Drive Capabilities
    GOOGLE_DRIVE_FILES_SEARCH = "google_drive.files.search"
    GOOGLE_DRIVE_FILES_GET = "google_drive.files.get"
    GOOGLE_DRIVE_FILES_LIST = "google_drive.files.list"

    # Slack Capabilities
    SLACK_MESSAGES_SEARCH = "slack.messages.search"
    SLACK_MESSAGES_GET = "slack.messages.get"
    SLACK_CHANNELS_LIST = "slack.channels.list"

    # Microsoft Graph Capabilities
    MICROSOFT_GRAPH_FILES_SEARCH = "microsoft_graph.files.search"
    MICROSOFT_GRAPH_FILES_GET = "microsoft_graph.files.get"
    MICROSOFT_GRAPH_MESSAGES_SEARCH = "microsoft_graph.messages.search"
    MICROSOFT_GRAPH_CALENDAR_READ = "microsoft_graph.calendar.events.read"

    # Generic Calendar Capabilities
    CALENDAR_LIST = "calendar.list"
    CALENDAR_EVENTS_LIST = "calendar.events.list"
    CALENDAR_EVENT_GET = "calendar.event.get"


# Map each connector type to its supported capabilities
CONNECTOR_TYPE_CAPABILITIES: Dict[str, List[str]] = {
    "google_drive": [
        ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
        ConnectorCapability.GOOGLE_DRIVE_FILES_GET.value,
        ConnectorCapability.GOOGLE_DRIVE_FILES_LIST.value,
    ],
    "slack": [
        ConnectorCapability.SLACK_MESSAGES_SEARCH.value,
        ConnectorCapability.SLACK_MESSAGES_GET.value,
        ConnectorCapability.SLACK_CHANNELS_LIST.value,
    ],
    "microsoft_graph": [
        ConnectorCapability.MICROSOFT_GRAPH_FILES_SEARCH.value,
        ConnectorCapability.MICROSOFT_GRAPH_FILES_GET.value,
        ConnectorCapability.MICROSOFT_GRAPH_MESSAGES_SEARCH.value,
        ConnectorCapability.MICROSOFT_GRAPH_CALENDAR_READ.value,
    ],
    "calendar": [
        ConnectorCapability.CALENDAR_LIST.value,
        ConnectorCapability.CALENDAR_EVENTS_LIST.value,
        ConnectorCapability.CALENDAR_EVENT_GET.value,
    ],
}


def get_capabilities_for_type(connector_type: str) -> List[str]:
    """Returns the list of valid capability names for a given connector type."""
    return CONNECTOR_TYPE_CAPABILITIES.get(connector_type, [])


def is_valid_capability(connector_type: str, capability: str) -> bool:
    """Checks if a capability string is valid for the specified connector type."""
    return capability in CONNECTOR_TYPE_CAPABILITIES.get(connector_type, [])
