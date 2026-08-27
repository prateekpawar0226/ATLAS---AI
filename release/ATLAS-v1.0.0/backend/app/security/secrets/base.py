"""Abstract base class for Secret Management in ATLAS."""

from abc import ABC, abstractmethod
from typing import Optional


class SecretProvider(ABC):
    """Abstract provider interface for accessing runtime sensitive credentials and keys."""

    @abstractmethod
    def get_secret(self, name: str, default: Optional[str] = None) -> Optional[str]:
        """Retrieves a secret value by name without logging or exposing it."""
        pass

    @abstractmethod
    def has_secret(self, name: str) -> bool:
        """Returns True if the secret exists and is non-empty."""
        pass
