"""Unit tests for Phase 13 configuration validation, environment rules, and secret management."""

import pytest
from app.core.config import Settings
from app.core.config_validator import validate_configuration, validate_and_enforce_configuration
from app.security.secrets import get_secret_provider, EnvironmentSecretProvider


def test_development_config_valid():
    """Verify development configuration passes validation."""
    dev_settings = Settings(
        ENVIRONMENT="development",
        DEBUG=True,
    )
    errors = validate_configuration(dev_settings)
    assert len(errors) == 0


def test_production_config_rejects_debug_true():
    """Verify production rejects DEBUG=True."""
    prod_settings = Settings(
        ENVIRONMENT="production",
        DEBUG=True,
        JWT_SECRET_KEY="a" * 32,
        CONNECTOR_ENCRYPTION_KEY="custom-non-default-fernet-key-32b",
        CORS_ORIGINS=["https://atlas.example.com"],
        DATABASE_URL="postgresql://user:pass@host:5432/db",
    )
    errors = validate_configuration(prod_settings)
    assert any("DEBUG must be disabled" in e for e in errors)


def test_production_config_rejects_default_and_short_jwt_secret():
    """Verify production rejects default or short JWT secrets."""
    prod_settings = Settings(
        ENVIRONMENT="production",
        DEBUG=False,
        JWT_SECRET_KEY="atlas-jwt-secret-key-development-mode-only-change-in-production",
        CONNECTOR_ENCRYPTION_KEY="custom-non-default-fernet-key-32b",
        CORS_ORIGINS=["https://atlas.example.com"],
        DATABASE_URL="postgresql://user:pass@host:5432/db",
    )
    errors = validate_configuration(prod_settings)
    assert any("JWT_SECRET_KEY is using the default development value" in e for e in errors)

    short_jwt_settings = Settings(
        ENVIRONMENT="production",
        DEBUG=False,
        JWT_SECRET_KEY="too-short-key",
        CONNECTOR_ENCRYPTION_KEY="custom-non-default-fernet-key-32b",
        CORS_ORIGINS=["https://atlas.example.com"],
        DATABASE_URL="postgresql://user:pass@host:5432/db",
    )
    errors2 = validate_configuration(short_jwt_settings)
    assert any("JWT_SECRET_KEY is too short" in e for e in errors2)


def test_production_config_rejects_wildcard_and_localhost_cors():
    """Verify production rejects wildcard or localhost CORS origins."""
    wildcard_settings = Settings(
        ENVIRONMENT="production",
        DEBUG=False,
        JWT_SECRET_KEY="a" * 32,
        CONNECTOR_ENCRYPTION_KEY="custom-non-default-fernet-key-32b",
        CORS_ORIGINS=["*"],
        DATABASE_URL="postgresql://user:pass@host:5432/db",
    )
    errors = validate_configuration(wildcard_settings)
    assert any("Wildcard CORS" in e for e in errors)

    localhost_settings = Settings(
        ENVIRONMENT="production",
        DEBUG=False,
        JWT_SECRET_KEY="a" * 32,
        CONNECTOR_ENCRYPTION_KEY="custom-non-default-fernet-key-32b",
        CORS_ORIGINS=["http://localhost:3000"],
        DATABASE_URL="postgresql://user:pass@host:5432/db",
    )
    errors2 = validate_configuration(localhost_settings)
    assert any("Localhost CORS origin" in e for e in errors2)


def test_production_config_rejects_sqlite():
    """Verify production rejects SQLite database."""
    sqlite_prod = Settings(
        ENVIRONMENT="production",
        DEBUG=False,
        JWT_SECRET_KEY="a" * 32,
        CONNECTOR_ENCRYPTION_KEY="custom-non-default-fernet-key-32b",
        CORS_ORIGINS=["https://atlas.example.com"],
        DATABASE_URL="sqlite:///./test.db",
    )
    errors = validate_configuration(sqlite_prod)
    assert any("SQLite is not supported in production" in e for e in errors)


def test_secret_values_never_leaked_in_validation_error():
    """Verify that validation errors do not leak the actual secret values."""
    raw_secret = "secret-super-sensitive-12345"
    bad_settings = Settings(
        ENVIRONMENT="production",
        DEBUG=False,
        JWT_SECRET_KEY=raw_secret,  # too short
        CONNECTOR_ENCRYPTION_KEY="dGVzdC1hdGxhcy1lbmNyeXB0aW9uLWtleS0zMmJ5dGVzISE=",
        CORS_ORIGINS=["https://atlas.example.com"],
        DATABASE_URL="postgresql://user:pass@host:5432/db",
    )
    with pytest.raises(ValueError) as exc_info:
        validate_and_enforce_configuration(bad_settings)

    err_text = str(exc_info.value)
    assert raw_secret not in err_text


def test_secret_provider_abstraction(monkeypatch):
    """Verify SecretProvider interface and EnvironmentSecretProvider functionality."""
    monkeypatch.setenv("TEST_APP_SECRET", "super_secret_token_123")
    provider = get_secret_provider()
    assert isinstance(provider, EnvironmentSecretProvider)

    assert provider.has_secret("TEST_APP_SECRET") is True
    assert provider.get_secret("TEST_APP_SECRET") == "super_secret_token_123"
    assert provider.has_secret("NON_EXISTENT_SECRET") is False
    assert provider.get_secret("NON_EXISTENT_SECRET", default="fallback") == "fallback"
