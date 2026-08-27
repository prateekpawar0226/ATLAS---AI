"""In-memory sliding-window rate limiter for sensitive authentication endpoints."""

import threading
import time
from collections import defaultdict
from typing import Dict, List, Tuple
from app.core.config import settings


class AuthRateLimiter:
    """Thread-safe sliding-window rate limiter for brute-force defense."""

    def __init__(self):
        self._lock = threading.Lock()
        self._attempts: Dict[str, List[float]] = defaultdict(list)

    def is_allowed(self, key: str, max_attempts: int = None, window_seconds: int = None) -> Tuple[bool, int, int]:
        """Checks if a request key is within permitted rate limits.
        
        Returns:
            (allowed: bool, current_attempts: int, retry_after_seconds: int)
        """
        max_attempts = max_attempts or settings.AUTH_RATE_LIMIT_LOGIN_MAX_ATTEMPTS
        window_seconds = window_seconds or settings.AUTH_RATE_LIMIT_WINDOW_SECONDS
        now = time.time()
        cutoff = now - window_seconds

        with self._lock:
            # Purge expired timestamps
            valid_timestamps = [t for t in self._attempts[key] if t > cutoff]
            self._attempts[key] = valid_timestamps

            if len(valid_timestamps) >= max_attempts:
                oldest = min(valid_timestamps)
                retry_after = max(1, int(oldest + window_seconds - now))
                return False, len(valid_timestamps), retry_after

            # Record this attempt
            self._attempts[key].append(now)
            return True, len(self._attempts[key]), 0

    def reset(self, key: str) -> None:
        """Resets recorded attempts for a key."""
        with self._lock:
            if key in self._attempts:
                del self._attempts[key]


auth_rate_limiter = AuthRateLimiter()
