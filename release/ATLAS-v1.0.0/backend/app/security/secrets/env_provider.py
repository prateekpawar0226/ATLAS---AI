"""Environment-based secret provider implementation for development, testing, and production."""

import os
from typing import Optional
from app.security.secrets.base import SecretProvider


class EnvironmentSecretProvider(SecretProvider):
    """Secret provider reading credentials securely from environment variables."""

    def __init__(self, prefix: str = ""):
        self.prefix = prefix

    def get_secret(self, name: str, default: Optional[str] = None) -> Optional[str]:
        env_key = f"{self.prefix}{name}" if self.prefix else name
        val = os.environ.get(env_key)
        if val is None or val == "":
            return default
        return val

    def has_secret(self, name: str) -> bool:
        env_key = f"{self.prefix}{name}" if self.prefix else name
        val = os.environ.get(env_key)
        return val is not None and val != ""
