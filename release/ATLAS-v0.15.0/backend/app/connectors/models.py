"""Normalized domain representations and pagination models for external connector objects."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Generic, List, Optional, TypeVar

T = TypeVar("T")


@dataclass
class ExternalDocument:
    """Normalized file/document object retrieved from an external cloud drive or storage system."""
    id: str
    connector_id: str
    external_id: str
    name: str
    mime_type: str
    size_bytes: Optional[int] = None
    modified_at: Optional[datetime] = None
    web_url: Optional[str] = None
    content_snippet: Optional[str] = None
    source_type: str = "google_drive"
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExternalMessage:
    """Normalized communication message retrieved from chat/collaboration platforms."""
    id: str
    connector_id: str
    external_id: str
    channel_id: str
    channel_name: Optional[str] = None
    sender_id: str = "unknown"
    sender_name: str = "Unknown"
    content: str = ""
    timestamp: Optional[datetime] = None
    web_url: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExternalChannel:
    """Normalized chat/collaboration channel or group."""
    id: str
    connector_id: str
    external_id: str
    name: str
    is_private: bool = False
    topic: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CalendarEvent:
    """Normalized calendar schedule event."""
    id: str
    connector_id: str
    external_id: str
    calendar_id: str
    title: str
    description: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location: Optional[str] = None
    attendees: List[str] = field(default_factory=list)
    status: str = "CONFIRMED"
    web_url: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class CalendarListEntry:
    """Normalized calendar identity entry."""
    id: str
    connector_id: str
    external_id: str
    name: str
    description: Optional[str] = None
    is_primary: bool = False


@dataclass
class ConnectorHealth:
    """Standardized connector health check response."""
    status: str  # CONNECTED, DEGRADED, ERROR, REVOKED
    is_healthy: bool
    latency_ms: float
    message: str
    checked_at: datetime


@dataclass
class PaginationParams:
    """Bounded pagination parameters for external API requests."""
    page_size: int = 20
    cursor: Optional[str] = None
    page_number: int = 1


@dataclass
class PaginatedResult(Generic[T]):
    """Generic container for paginated external API results."""
    items: List[T] = field(default_factory=list)
    next_cursor: Optional[str] = None
    has_more: bool = False
    total_count: Optional[int] = None
