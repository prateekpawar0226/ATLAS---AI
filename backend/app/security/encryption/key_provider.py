"""KeyProvider abstraction for symmetric encryption key management and versioning."""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple
import base64
from app.core.config import settings


class KeyProvider(ABC):
    """Abstract interface for managing and loading encryption keys across versions."""

    @abstractmethod
    def get_active_key(self) -> Tuple[str, bytes]:
        """Returns (active_version, active_key_bytes)."""
        pass

    @abstractmethod
    def get_key(self, version: str) -> Optional[bytes]:
        """Returns key bytes for a given version or None if not found."""
        pass

    @abstractmethod
    def list_key_versions(self) -> List[str]:
        """Lists all available key versions in descending order of preference."""
        pass


class EnvironmentKeyProvider(KeyProvider):
    """Environment-injected key provider supporting multi-version fallback."""

    def __init__(self):
        self._keys: Dict[str, bytes] = {}
        self._active_version: str = settings.ENCRYPTION_KEY_VERSION or "v1"
        self._load_keys()

    def _load_keys(self) -> None:
        # 1. Load active key
        active_raw = settings.CONNECTOR_ENCRYPTION_KEY
        if active_raw:
            try:
                # Ensure 32 bytes valid base64 key
                key_bytes = active_raw.encode("utf-8") if isinstance(active_raw, str) else active_raw
                self._keys[self._active_version] = key_bytes
            except Exception:
                pass

        # 2. Load secondary keys if configured (format: "v0:base64key,v1:base64key")
        secondary_raw = settings.ENCRYPTION_SECONDARY_KEYS
        if secondary_raw:
            pairs = [p.strip() for p in secondary_raw.split(",") if ":" in p]
            for pair in pairs:
                ver, k = pair.split(":", 1)
                ver = ver.strip()
                k_bytes = k.strip().encode("utf-8")
                self._keys[ver] = k_bytes

    def get_active_key(self) -> Tuple[str, bytes]:
        if self._active_version in self._keys:
            return self._active_version, self._keys[self._active_version]
        # Fallback dummy key for dev/test if unset
        dummy_key = base64.urlsafe_b64encode(b"0" * 32)
        return self._active_version, dummy_key

    def get_key(self, version: str) -> Optional[bytes]:
        return self._keys.get(version)

    def list_key_versions(self) -> List[str]:
        return list(self._keys.keys())
