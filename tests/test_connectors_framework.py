"""Tests for Connector Registry, lifecycle, capability discovery, and mock operations."""

import pytest
from app.connectors.base import BaseConnector
from app.connectors.models import ConnectorHealth, ExternalDocument, ExternalMessage, CalendarEvent
from app.connectors.permissions import ConnectorCapability
from app.connectors.providers.mock import MockConnectorProvider
from app.connectors.registry import ConnectorRegistry, connector_registry
from app.connectors.service import connector_service
from app.models.connector import ConnectorConnection


def test_connector_registry_registration_and_lookup():
    """Verify registry stores connectors, detects duplicates, and lists metadata."""
    reg = ConnectorRegistry()
    mock_conn = MockConnectorProvider(connector_type="custom_mock", display_name="Custom Mock")
    reg.register(mock_conn)

    assert reg.has_connector("custom_mock")
    retrieved = reg.get("custom_mock")
    assert retrieved.connector_type == "custom_mock"

    # Duplicate registration should raise ValueError
    with pytest.raises(ValueError, match="already registered"):
        reg.register(mock_conn)

    # Metadata export
    catalog = reg.list_connectors()
    assert len(catalog) == 1
    assert catalog[0]["connector_type"] == "custom_mock"
    assert len(catalog[0]["capabilities"]) > 0


def test_default_connector_registry_contains_phase10_adapters():
    """Verify global connector_registry includes Google Drive, Slack, Microsoft Graph, and Calendar."""
    assert connector_registry.has_connector("google_drive")
    assert connector_registry.has_connector("slack")
    assert connector_registry.has_connector("microsoft_graph")
    assert connector_registry.has_connector("calendar")


def test_mock_provider_drive_capabilities():
    """Test mock provider file search and file retrieval."""
    provider = MockConnectorProvider()

    # Search
    search_res = provider.execute(ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value, {}, {"query": "Financial"})
    assert search_res.total_count >= 1
    assert any("Financial" in d.name for d in search_res.items)

    # Get specific document
    doc = provider.execute(ConnectorCapability.GOOGLE_DRIVE_FILES_GET.value, {}, {"file_id": "ext-file-101"})
    assert doc is not None
    assert doc.name == "Q4_Financial_Strategy.pdf"
    assert "revenue forecast" in doc.content_snippet


def test_mock_provider_slack_capabilities():
    """Test mock provider message search, get message, and channel list."""
    provider = MockConnectorProvider()

    # Search
    search_res = provider.execute(ConnectorCapability.SLACK_MESSAGES_SEARCH.value, {}, {"query": "Deployment"})
    assert search_res.total_count >= 1
    assert any("Deployment" in m.content for m in search_res.items)

    # Channels
    chans = provider.execute(ConnectorCapability.SLACK_CHANNELS_LIST.value, {}, {})
    assert len(chans.items) >= 2


def test_mock_provider_calendar_capabilities():
    """Test mock provider calendar list and events retrieval."""
    provider = MockConnectorProvider()

    # List calendars
    cals = provider.execute(ConnectorCapability.CALENDAR_LIST.value, {}, {})
    assert len(cals) >= 1
    assert cals[0].is_primary is True

    # Events
    events = provider.execute(ConnectorCapability.CALENDAR_EVENTS_LIST.value, {}, {})
    assert len(events.items) >= 1
    assert events.items[0].title == "Executive Operations Sync"


def test_connector_connection_lifecycle(db_session, auth_org, auth_user):
    """Test connection creation, health checking, updating, and disconnecting."""
    org_id = auth_org.id
    user_id = auth_user.id

    # 1. Create connection
    conn = connector_service.create_connection(
        db=db_session,
        organization_id=org_id,
        connector_type="google_drive",
        display_name="Enterprise Google Drive",
        credentials={"access_token": "mock_token_drive_123"},
        external_account_id="admin@company.com",
        user_id=user_id,
    )
    assert conn.id is not None
    assert conn.status == "CONNECTED"
    assert conn.organization_id == org_id

    # 2. Health check
    health = connector_service.health_check_connection(db=db_session, connection_id=conn.id, organization_id=org_id)
    assert health.is_healthy is True
    assert health.status == "CONNECTED"

    # 3. Disconnect
    disc = connector_service.disconnect_connection(db=db_session, connection_id=conn.id, organization_id=org_id)
    assert disc.status == "DISCONNECTED"

    # 4. Delete
    deleted = connector_service.delete_connection(db=db_session, connection_id=conn.id, organization_id=org_id)
    assert deleted is True
    assert connector_service.get_connection(db=db_session, connection_id=conn.id, organization_id=org_id) is None
