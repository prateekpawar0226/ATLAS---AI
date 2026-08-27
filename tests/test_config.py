import os
from app.core.config import Settings


def test_default_settings():
    """Verify default configuration parameters are correctly set."""
    settings = Settings()
    assert settings.PROJECT_NAME == "ATLAS AI Employee OS"
    assert settings.VERSION in ["0.1.0", "0.2.0", "0.3.0", "0.4.0", "0.5.0", "0.6.0", "0.7.0", "0.8.0", "0.9.0", "0.10.0", "0.11.0", "0.12.0", "0.13.0", "0.14.0", "0.15.0", "1.0.0"]
    assert settings.ENVIRONMENT in ["development", "testing", "production"]
    assert settings.API_V1_STR == "/api/v1"
    assert isinstance(settings.CORS_ORIGINS, list)
    assert len(settings.CORS_ORIGINS) > 0


def test_cors_origins_parsing():
    """Test parsing of CORS origins from JSON string and list formats."""
    # List format
    s1 = Settings(CORS_ORIGINS=["http://example.com", "http://test.com"])
    assert "http://example.com" in s1.CORS_ORIGINS
    assert "http://test.com" in s1.CORS_ORIGINS

    # JSON string format
    s2 = Settings(CORS_ORIGINS='["http://domain1.com", "http://domain2.com"]')
    assert "http://domain1.com" in s2.CORS_ORIGINS
    assert "http://domain2.com" in s2.CORS_ORIGINS

    # Comma-separated string format
    s3 = Settings(CORS_ORIGINS="http://alpha.com, http://beta.com")
    assert "http://alpha.com" in s3.CORS_ORIGINS
    assert "http://beta.com" in s3.CORS_ORIGINS


def test_database_url_assembly():
    """Test database URL assembly logic."""
    # Custom values
    custom_settings = Settings(
        POSTGRES_SERVER="db.internal",
        POSTGRES_PORT=5433,
        POSTGRES_USER="testuser",
        POSTGRES_PASSWORD="testpassword",
        POSTGRES_DB="test_atlas",
        DATABASE_URL=None,
    )
    expected_url = "postgresql://testuser:testpassword@db.internal:5433/test_atlas"
    assert custom_settings.sync_database_url == expected_url

    # Explicit override
    override_settings = Settings(
        DATABASE_URL="postgresql://custom:custom@localhost:5432/custom_db"
    )
    assert override_settings.sync_database_url == "postgresql://custom:custom@localhost:5432/custom_db"
