"""Secret management abstraction package."""

from app.security.secrets.base import SecretProvider
from app.security.secrets.env_provider import EnvironmentSecretProvider

_default_provider: SecretProvider = EnvironmentSecretProvider()


def get_secret_provider() -> SecretProvider:
    """Returns the globally configured SecretProvider."""
    return _default_provider


def set_secret_provider(provider: SecretProvider) -> None:
    """Overrides the global SecretProvider (useful for testing)."""
    global _default_provider
    _default_provider = provider


__all__ = [
    "SecretProvider",
    "EnvironmentSecretProvider",
    "get_secret_provider",
    "set_secret_provider",
]
