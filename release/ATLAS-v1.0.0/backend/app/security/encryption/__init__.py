"""Security encryption and key rotation package."""

from app.security.encryption.key_provider import KeyProvider, EnvironmentKeyProvider
from app.security.encryption.rotation import KeyRotationService

_key_provider = None
_key_rotation_service = None


def get_key_provider() -> KeyProvider:
    global _key_provider
    if _key_provider is None:
        _key_provider = EnvironmentKeyProvider()
    return _key_provider


def get_key_rotation_service() -> KeyRotationService:
    global _key_rotation_service
    if _key_rotation_service is None:
        _key_rotation_service = KeyRotationService(get_key_provider())
    return _key_rotation_service


__all__ = [
    "KeyProvider",
    "EnvironmentKeyProvider",
    "KeyRotationService",
    "get_key_provider",
    "get_key_rotation_service",
]
