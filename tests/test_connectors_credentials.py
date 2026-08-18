"""Tests for credential encryption at rest, decryption, and audit sanitization."""

import pytest
from app.connectors.audit import connector_audit_service
from app.connectors.credentials import CredentialStore, credential_store
from app.connectors.exceptions import ConnectorAuthError
from app.models.connector import ConnectorConnection


def test_credential_encryption_and_decryption():
    """Verify CredentialStore encrypts credentials using Fernet and decrypts without data loss."""
    raw_credentials = {
        "access_token": "ya29.a0AfH6SMB_secret_drive_token",
        "refresh_token": "1//04_refresh_secret",
        "client_secret": "GOCSPX-super_secret_client_key",
        "expires_in": 3600,
    }

    encrypted = credential_store.encrypt_credentials(raw_credentials)
    assert encrypted != ""
    assert "ya29" not in encrypted  # Plaintext token must not be in ciphertext
    assert "GOCSPX" not in encrypted

    decrypted = credential_store.decrypt_credentials(encrypted)
    assert decrypted["access_token"] == raw_credentials["access_token"]
    assert decrypted["refresh_token"] == raw_credentials["refresh_token"]
    assert decrypted["client_secret"] == raw_credentials["client_secret"]


def test_corrupted_ciphertext_raises_auth_error():
    """Verify tampering with encrypted credentials raises ConnectorAuthError."""
    with pytest.raises(ConnectorAuthError, match="Failed to decrypt connector credentials"):
        credential_store.decrypt_credentials("invalid_tampered_ciphertext_string_12345")


def test_audit_metadata_scrubbing():
    """Verify sensitive credential keys are redacted in audit trail logs."""
    raw_details = {
        "access_token": "secret_token_12345",
        "api_key": "sk-1234567890abcdef",
        "bearer_token": "Bearer eyJhbGci...",
        "user_password": "super_secret_password",
        "safe_query": "quarterly revenue metrics",
        "nested": {
            "client_secret": "hidden_secret",
            "count": 42,
        },
    }

    sanitized = connector_audit_service.sanitize_metadata(raw_details)
    assert sanitized["access_token"] == "[REDACTED]"
    assert sanitized["api_key"] == "[REDACTED]"
    assert sanitized["bearer_token"] == "[REDACTED]"
    assert sanitized["user_password"] == "[REDACTED]"
    assert sanitized["safe_query"] == "quarterly revenue metrics"
    assert sanitized["nested"]["client_secret"] == "[REDACTED]"
    assert sanitized["nested"]["count"] == 42
