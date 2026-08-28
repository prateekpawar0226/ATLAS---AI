"""Startup configuration validator and environment rules enforcement."""

from typing import List
from app.core.config import Settings


DEFAULT_DEV_JWT_SECRET = "atlas-jwt-secret-key-development-mode-only-change-in-production"
DEFAULT_DEV_ENCRYPTION_KEY = "dGVzdC1hdGxhcy1lbmNyeXB0aW9uLWtleS0zMmJ5dGVzISE="


def validate_configuration(settings: Settings) -> List[str]:
    """Validates runtime configuration against environment rules.
    
    Returns a list of human-readable error messages without ever exposing secret values.
    """
    errors: List[str] = []
    env = (settings.ENVIRONMENT or "development").lower()

    # 1. Environment profile check
    if env not in ["development", "test", "testing", "staging", "production"]:
        errors.append(f"Invalid ENVIRONMENT '{env}'. Must be one of: development, test, staging, production.")

    # 2. Production / Staging Hardened Checks
    if env in ["production", "staging"]:
        # Debug must be False
        if settings.DEBUG:
            errors.append(f"DEBUG must be disabled (False) in {env} environment.")

        # JWT Secret Key Validation
        if not settings.JWT_SECRET_KEY:
            errors.append("JWT_SECRET_KEY is required and cannot be empty.")
        elif settings.JWT_SECRET_KEY == DEFAULT_DEV_JWT_SECRET or "development-mode-only" in settings.JWT_SECRET_KEY:
            errors.append("JWT_SECRET_KEY is using the default development value. A secure secret is required.")
        elif len(settings.JWT_SECRET_KEY) < 32:
            errors.append("JWT_SECRET_KEY is too short. Minimum length is 32 characters in production.")

        # Connector Encryption Key Validation
        if not settings.CONNECTOR_ENCRYPTION_KEY:
            errors.append("CONNECTOR_ENCRYPTION_KEY is required.")
        elif settings.CONNECTOR_ENCRYPTION_KEY == DEFAULT_DEV_ENCRYPTION_KEY:
            errors.append("CONNECTOR_ENCRYPTION_KEY is using the default development test key. A dedicated Fernet key is required.")

        # CORS Origins Validation
        if not settings.CORS_ORIGINS:
            errors.append(f"CORS_ORIGINS cannot be empty in {env} environment.")
        elif isinstance(settings.CORS_ORIGINS, list):
            if "*" in settings.CORS_ORIGINS and not getattr(settings, "ALLOW_WILDCARD_CORS", False):
                errors.append("Wildcard CORS ('*') is strictly prohibited in production/staging environments.")
            for origin in settings.CORS_ORIGINS:
                if origin.startswith("http://localhost") or origin.startswith("http://127.0.0.1"):
                    if env == "production" and not getattr(settings, "ALLOW_WILDCARD_CORS", False):
                        errors.append(f"Localhost CORS origin '{origin}' is not permitted in production.")

        # Database Engine Validation
        db_url = settings.sync_database_url.lower()
        if "sqlite" in db_url and env == "production" and not getattr(settings, "ALLOW_SQLITE_IN_PROD", False):
            errors.append("SQLite is not supported in production. PostgreSQL connection is required.")

    # 3. Universal Sanity Checks
    if settings.MAX_UPLOAD_SIZE_BYTES <= 0:
        errors.append("MAX_UPLOAD_SIZE_BYTES must be a positive integer.")

    if settings.CHUNK_SIZE <= 0 or settings.CHUNK_OVERLAP < 0:
        errors.append("CHUNK_SIZE must be positive and CHUNK_OVERLAP non-negative.")

    if settings.CHUNK_OVERLAP >= settings.CHUNK_SIZE:
        errors.append("CHUNK_OVERLAP must be strictly less than CHUNK_SIZE.")

    if settings.DATABASE_POOL_SIZE <= 0:
        errors.append("DATABASE_POOL_SIZE must be a positive integer.")

    return errors


def validate_and_enforce_configuration(settings: Settings) -> None:
    """Enforces configuration validity on application startup.
    
    Raises ValueError on configuration validation failures.
    """
    errors = validate_configuration(settings)
    if errors:
        error_msg = "Startup configuration validation failed:\n" + "\n".join(f" - {e}" for e in errors)
        raise ValueError(error_msg)
