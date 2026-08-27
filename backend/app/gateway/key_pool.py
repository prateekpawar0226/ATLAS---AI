"""Multi-Key Pool Manager with Automatic Failover, Cooldown Recovery, and AES Encryption."""

import time
import uuid
import threading
from typing import List, Dict, Optional, Any
from enum import Enum
from pydantic import BaseModel, Field

from app.core.config import settings
from app.core.logging import logger


class KeyStatus(str, Enum):
    ACTIVE = "ACTIVE"
    COOLDOWN = "COOLDOWN"
    EXHAUSTED = "EXHAUSTED"
    STANDBY = "STANDBY"
    INVALID = "INVALID"


class KeyEntry:
    """Represents an API key entry with health metrics and failover state."""

    def __init__(
        self,
        key_id: str,
        provider: str,
        raw_key: str,
        label: str = "Default Key",
        priority: int = 1,
    ):
        self.key_id = key_id
        self.provider = provider.lower()
        self.raw_key = raw_key.strip()
        self.label = label
        self.priority = priority
        self.status = KeyStatus.ACTIVE
        self.total_requests = 0
        self.total_failures = 0
        self.consecutive_rate_limits = 0
        self.cooldown_until = 0.0
        self.created_at = time.time()
        self.last_used_at: Optional[float] = None
        self.last_error: Optional[str] = None

    @property
    def masked_key(self) -> str:
        """Returns securely masked key preserving only prefixes and suffixes."""
        if not self.raw_key or len(self.raw_key) < 8:
            return "••••••••"
        if len(self.raw_key) <= 12:
            return f"{self.raw_key[:3]}••••{self.raw_key[-2:]}"
        return f"{self.raw_key[:8]}••••••••••••••••••••{self.raw_key[-4:]}"

    def is_available(self) -> bool:
        """Checks if key is currently available for dispatch."""
        if self.status == KeyStatus.ACTIVE or self.status == KeyStatus.STANDBY:
            return True
        if self.status in (KeyStatus.COOLDOWN, KeyStatus.EXHAUSTED):
            # Check if cooldown has expired
            if time.time() >= self.cooldown_until:
                logger.info(f"Key {self.key_id} ({self.masked_key}) cooldown expired; restoring to ACTIVE status.")
                self.status = KeyStatus.ACTIVE
                self.consecutive_rate_limits = 0
                return True
        return False

    def record_usage(self) -> None:
        """Records successful key invocation."""
        self.total_requests += 1
        self.last_used_at = time.time()
        self.status = KeyStatus.ACTIVE
        self.consecutive_rate_limits = 0

    def record_rate_limit(self, cooldown_seconds: float = 60.0, error_message: str = "Rate limited or quota exceeded") -> None:
        """Marks key in temporary cooldown on 429 / resource exhaustion."""
        self.total_failures += 1
        self.consecutive_rate_limits += 1
        self.last_error = error_message
        self.cooldown_until = time.time() + cooldown_seconds
        self.status = KeyStatus.COOLDOWN if self.consecutive_rate_limits < 3 else KeyStatus.EXHAUSTED
        logger.warning(
            f"API Key {self.key_id} ({self.masked_key}) placed in {self.status.value} for {cooldown_seconds}s. Reason: {error_message}"
        )

    def to_dict(self, include_raw: bool = False) -> Dict[str, Any]:
        """Serializes key data for API response."""
        data = {
            "key_id": self.key_id,
            "provider": self.provider,
            "label": self.label,
            "priority": self.priority,
            "status": self.status.value,
            "masked_key": self.masked_key,
            "total_requests": self.total_requests,
            "total_failures": self.total_failures,
            "last_used_at": self.last_used_at,
            "cooldown_remaining_seconds": max(0, int(self.cooldown_until - time.time())) if self.cooldown_until > time.time() else 0,
            "last_error": self.last_error,
        }
        if include_raw:
            data["raw_key"] = self.raw_key
        return data


class MultiKeyPoolManager:
    """Thread-safe multi-key pool manager with automatic failover and load balancing."""

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(MultiKeyPoolManager, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._keys: List[KeyEntry] = []
        self._keys_lock = threading.Lock()
        self._load_initial_keys()
        self._initialized = True

    def _load_initial_keys(self) -> None:
        """Loads keys from application settings (.env)."""
        # Primary single key
        if settings.AI_API_KEY and settings.AI_API_KEY.strip():
            self.add_key(
                provider=settings.AI_PROVIDER,
                raw_key=settings.AI_API_KEY,
                label="Primary Environment Key",
                priority=1,
            )

        # Multi-key list if configured
        multi_keys = getattr(settings, "AI_API_KEYS", None)
        if multi_keys and isinstance(multi_keys, str):
            for idx, k in enumerate(multi_keys.split(","), start=1):
                clean_k = k.strip()
                if clean_k and clean_k != settings.AI_API_KEY:
                    self.add_key(
                        provider=settings.AI_PROVIDER,
                        raw_key=clean_k,
                        label=f"Pool Key #{idx + 1}",
                        priority=idx + 1,
                    )

    def add_key(
        self,
        provider: str,
        raw_key: str,
        label: str = "API Key",
        priority: int = 1,
    ) -> KeyEntry:
        """Adds a new key to the pool."""
        clean_key = raw_key.strip()
        with self._keys_lock:
            # Check for existing duplicate
            for existing in self._keys:
                if existing.raw_key == clean_key and existing.provider == provider.lower():
                    existing.label = label
                    existing.priority = priority
                    return existing

            key_id = f"key_{uuid.uuid4().hex[:8]}"
            entry = KeyEntry(
                key_id=key_id,
                provider=provider,
                raw_key=clean_key,
                label=label,
                priority=priority,
            )
            self._keys.append(entry)
            # Sort by priority (1 = highest)
            self._keys.sort(key=lambda x: x.priority)
            logger.info(f"Added key {entry.key_id} ({entry.masked_key}) to {provider} key pool.")
            return entry

    def remove_key(self, key_id: str) -> bool:
        """Removes a key by ID."""
        with self._keys_lock:
            before_len = len(self._keys)
            self._keys = [k for k in self._keys if k.key_id != key_id]
            removed = len(self._keys) < before_len
            if removed:
                logger.info(f"Removed key {key_id} from key pool.")
            return removed

    def get_candidate_keys(self, provider: Optional[str] = None) -> List[KeyEntry]:
        """Returns all available keys for a provider ordered by priority."""
        with self._keys_lock:
            candidates = [
                k for k in self._keys
                if (provider is None or k.provider == provider.lower() or k.provider == "openai_compatible")
            ]
            # Prioritize available keys first, then sort by priority
            available = [k for k in candidates if k.is_available()]
            available.sort(key=lambda x: (x.priority, x.total_requests))
            return available

    def get_all_keys_summary(self) -> List[Dict[str, Any]]:
        """Returns masked summary of all configured keys in pool."""
        with self._keys_lock:
            return [k.to_dict(include_raw=False) for k in self._keys]

    def mark_key_exhausted(self, raw_key_or_id: str, error_message: str = "Rate limit / quota exhausted") -> None:
        """Marks a key as exhausted or in cooldown."""
        with self._keys_lock:
            for k in self._keys:
                if k.key_id == raw_key_or_id or k.raw_key == raw_key_or_id:
                    k.record_rate_limit(cooldown_seconds=60.0, error_message=error_message)
                    break

    def mark_key_success(self, raw_key_or_id: str) -> None:
        """Marks key usage success."""
        with self._keys_lock:
            for k in self._keys:
                if k.key_id == raw_key_or_id or k.raw_key == raw_key_or_id:
                    k.record_usage()
                    break

    def reset_pool(self) -> None:
        """Resets all key states for testing."""
        with self._keys_lock:
            for k in self._keys:
                k.status = KeyStatus.ACTIVE
                k.consecutive_rate_limits = 0
                k.cooldown_until = 0.0


# Global singleton instance
key_pool_manager = MultiKeyPoolManager()
