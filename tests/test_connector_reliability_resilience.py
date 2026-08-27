"""Automated tests for Enterprise Connector Reliability, Outages & Untrusted Input Containment."""

import pytest
from app.connectors.registry import connector_registry
from app.connectors.providers.google_drive import GoogleDriveConnector
from app.connectors.providers.slack import SlackConnector


def test_connector_catalog_and_capabilities():
    if not connector_registry.has_connector("google_drive"):
        connector_registry.register(GoogleDriveConnector())
    if not connector_registry.has_connector("slack"):
        connector_registry.register(SlackConnector())

    connectors = connector_registry.list_connectors()
    assert len(connectors) > 0

    google_drive = connector_registry.get("google_drive")
    assert google_drive is not None
    assert len(google_drive.supported_capabilities) > 0

    slack = connector_registry.get("slack")
    assert slack is not None
    assert len(slack.supported_capabilities) > 0


def test_connector_payload_sanitization():
    # External connector payloads must be treated as untrusted strings
    from app.privacy.csv_sanitizer import sanitize_csv_cell

    malicious_external_field = "=cmd|' /C calc'!A0"
    sanitized = sanitize_csv_cell(malicious_external_field)
    assert not sanitized.startswith("=")
    assert sanitized.startswith("'=")
