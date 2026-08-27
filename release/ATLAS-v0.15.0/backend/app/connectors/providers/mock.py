"""Deterministic Mock Connector Provider for local development, automated testing, and zero-cost CI."""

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
from app.connectors.models import (
    CalendarEvent,
    CalendarListEntry,
    ConnectorHealth,
    ExternalChannel,
    ExternalDocument,
    ExternalMessage,
    PaginatedResult,
)
from app.connectors.permissions import ConnectorCapability


class MockConnectorProvider(BaseConnector):
    """Simulates external service operations across all 4 connector domains without external network dependencies."""

    def __init__(self, connector_type: str = "mock", display_name: str = "Mock Enterprise Connector"):
        self._connector_type = connector_type
        self._display_name = display_name
        self.should_fail_auth = False
        self.should_timeout = False
        self.should_rate_limit = False
        self.should_be_unavailable = False
        self.rate_limit_retry_after = 30
        self.call_count = 0

        # Sample mock data sets
        self._mock_documents = [
            ExternalDocument(
                id="mock-doc-1",
                connector_id="mock-conn-id",
                external_id="ext-file-101",
                name="Q4_Financial_Strategy.pdf",
                mime_type="application/pdf",
                size_bytes=1048576,
                modified_at=datetime(2026, 8, 15, 12, 0, 0, tzinfo=timezone.utc),
                web_url="https://drive.mock.local/files/ext-file-101",
                content_snippet="Q4 revenue forecast indicates 28% year-over-year growth across enterprise SaaS tiers.",
                source_type="google_drive",
            ),
            ExternalDocument(
                id="mock-doc-2",
                connector_id="mock-conn-id",
                external_id="ext-file-102",
                name="Security_Compliance_Audit_2026.docx",
                mime_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                size_bytes=524288,
                modified_at=datetime(2026, 8, 16, 9, 30, 0, tzinfo=timezone.utc),
                web_url="https://drive.mock.local/files/ext-file-102",
                content_snippet="All data at rest is encrypted with authenticated AES-GCM and strict tenant partitioning.",
                source_type="google_drive",
            ),
        ]

        self._mock_messages = [
            ExternalMessage(
                id="mock-msg-1",
                connector_id="mock-conn-id",
                external_id="msg-201",
                channel_id="C1001",
                channel_name="engineering-general",
                sender_id="U1001",
                sender_name="Sarah Connor",
                content="Deployment for ATLAS v0.10.0 connectors completed successfully across all test nodes.",
                timestamp=datetime(2026, 8, 17, 10, 15, 0, tzinfo=timezone.utc),
                web_url="https://slack.mock.local/archives/C1001/p1700000001",
            ),
            ExternalMessage(
                id="mock-msg-2",
                connector_id="mock-conn-id",
                external_id="msg-202",
                channel_id="C1002",
                channel_name="operations-alerts",
                sender_id="U1002",
                sender_name="Alex Vance",
                content="Reminder: Quarterly operational review meeting scheduled for tomorrow at 2 PM UTC.",
                timestamp=datetime(2026, 8, 17, 11, 0, 0, tzinfo=timezone.utc),
                web_url="https://slack.mock.local/archives/C1002/p1700000002",
            ),
        ]

        self._mock_channels = [
            ExternalChannel(
                id="mock-chan-1",
                connector_id="mock-conn-id",
                external_id="C1001",
                name="engineering-general",
                is_private=False,
                topic="Engineering announcements and discussions",
            ),
            ExternalChannel(
                id="mock-chan-2",
                connector_id="mock-conn-id",
                external_id="C1002",
                name="operations-alerts",
                is_private=False,
                topic="Automated infrastructure and operational notifications",
            ),
        ]

        self._mock_events = [
            CalendarEvent(
                id="mock-evt-1",
                connector_id="mock-conn-id",
                external_id="evt-301",
                calendar_id="primary",
                title="Executive Operations Sync",
                description="Weekly alignment on AI Employee deployment KPIs and connector throughput.",
                start_time=datetime(2026, 8, 18, 14, 0, 0, tzinfo=timezone.utc),
                end_time=datetime(2026, 8, 18, 15, 0, 0, tzinfo=timezone.utc),
                location="Virtual Boardroom 1",
                attendees=["sarah@company.com", "alex@company.com", "operations@company.com"],
                status="CONFIRMED",
                web_url="https://calendar.mock.local/event/evt-301",
            ),
        ]

    @property
    def connector_type(self) -> str:
        return self._connector_type

    @property
    def display_name(self) -> str:
        return self._display_name

    @property
    def supported_capabilities(self) -> List[str]:
        return [
            # Drive
            ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
            ConnectorCapability.GOOGLE_DRIVE_FILES_GET.value,
            ConnectorCapability.GOOGLE_DRIVE_FILES_LIST.value,
            # Slack
            ConnectorCapability.SLACK_MESSAGES_SEARCH.value,
            ConnectorCapability.SLACK_MESSAGES_GET.value,
            ConnectorCapability.SLACK_CHANNELS_LIST.value,
            # Microsoft Graph
            ConnectorCapability.MICROSOFT_GRAPH_FILES_SEARCH.value,
            ConnectorCapability.MICROSOFT_GRAPH_FILES_GET.value,
            ConnectorCapability.MICROSOFT_GRAPH_MESSAGES_SEARCH.value,
            ConnectorCapability.MICROSOFT_GRAPH_CALENDAR_READ.value,
            # Calendar
            ConnectorCapability.CALENDAR_LIST.value,
            ConnectorCapability.CALENDAR_EVENTS_LIST.value,
            ConnectorCapability.CALENDAR_EVENT_GET.value,
        ]

    def _check_simulated_faults(self) -> None:
        """Injects simulated faults when configured for resilience testing."""
        self.call_count += 1
        if self.should_fail_auth:
            raise ConnectorAuthError("Mock authentication failed: Invalid or expired credentials", connector_type=self.connector_type)
        if self.should_timeout:
            raise ConnectorTimeoutError("Mock connector timed out after 15.0s", connector_type=self.connector_type)
        if self.should_rate_limit:
            raise ConnectorRateLimitError(
                "Mock rate limit exceeded (HTTP 429)",
                connector_type=self.connector_type,
                retry_after=self.rate_limit_retry_after,
            )
        if self.should_be_unavailable:
            raise ConnectorUnavailableError("Mock provider service temporarily unavailable (HTTP 503)", connector_type=self.connector_type)

    def health_check(self, credentials: Dict[str, Any]) -> ConnectorHealth:
        start_time = time.time()
        self._check_simulated_faults()
        latency = (time.time() - start_time) * 1000.0

        return ConnectorHealth(
            status="CONNECTED",
            is_healthy=True,
            latency_ms=round(latency, 2),
            message="Mock connector operational and authorized",
            checked_at=datetime.now(timezone.utc),
        )

    def execute(self, capability: str, credentials: Dict[str, Any], params: Dict[str, Any]) -> Any:
        self._check_simulated_faults()
        self.validate_capability_supported(capability)

        query = params.get("query", "").lower()
        limit = params.get("limit", 20)

        # 1. Drive / Files capabilities
        if capability in [
            ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
            ConnectorCapability.GOOGLE_DRIVE_FILES_LIST.value,
            ConnectorCapability.MICROSOFT_GRAPH_FILES_SEARCH.value,
        ]:
            if query:
                matched = [
                    d for d in self._mock_documents
                    if query in d.name.lower() or (d.content_snippet and query in d.content_snippet.lower())
                ]
            else:
                matched = self._mock_documents
            return PaginatedResult(items=matched[:limit], total_count=len(matched), has_more=False)

        if capability in [
            ConnectorCapability.GOOGLE_DRIVE_FILES_GET.value,
            ConnectorCapability.MICROSOFT_GRAPH_FILES_GET.value,
        ]:
            file_id = params.get("file_id") or params.get("external_id")
            for doc in self._mock_documents:
                if doc.external_id == file_id or doc.id == file_id:
                    return doc
            return None

        # 2. Slack / Message capabilities
        if capability in [
            ConnectorCapability.SLACK_MESSAGES_SEARCH.value,
            ConnectorCapability.MICROSOFT_GRAPH_MESSAGES_SEARCH.value,
        ]:
            if query:
                matched = [
                    m for m in self._mock_messages
                    if query in m.content.lower() or query in m.sender_name.lower()
                ]
            else:
                matched = self._mock_messages
            return PaginatedResult(items=matched[:limit], total_count=len(matched), has_more=False)

        if capability == ConnectorCapability.SLACK_MESSAGES_GET.value:
            message_id = params.get("message_id") or params.get("external_id")
            for msg in self._mock_messages:
                if msg.external_id == message_id or msg.id == message_id:
                    return msg
            return None

        if capability == ConnectorCapability.SLACK_CHANNELS_LIST.value:
            return PaginatedResult(items=self._mock_channels[:limit], total_count=len(self._mock_channels), has_more=False)

        # 3. Calendar capabilities
        if capability in [
            ConnectorCapability.CALENDAR_EVENTS_LIST.value,
            ConnectorCapability.MICROSOFT_GRAPH_CALENDAR_READ.value,
        ]:
            return PaginatedResult(items=self._mock_events[:limit], total_count=len(self._mock_events), has_more=False)

        if capability == ConnectorCapability.CALENDAR_EVENT_GET.value:
            event_id = params.get("event_id") or params.get("external_id")
            for evt in self._mock_events:
                if evt.external_id == event_id or evt.id == event_id:
                    return evt
            return None

        if capability == ConnectorCapability.CALENDAR_LIST.value:
            entry = CalendarListEntry(
                id="cal-1",
                connector_id="mock-conn-id",
                external_id="primary",
                name="Primary Work Calendar",
                is_primary=True,
            )
            return [entry]

        raise ConnectorPermissionError(f"Unhandled mock capability: {capability}")
