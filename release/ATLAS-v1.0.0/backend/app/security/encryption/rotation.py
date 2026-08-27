"""Version-aware encryption and zero-downtime key rotation service."""

from typing import Optional, Tuple
from cryptography.fernet import Fernet, InvalidToken
from app.security.encryption.key_provider import KeyProvider, EnvironmentKeyProvider


class KeyRotationService:
    """Handles versioned encryption, legacy decryption fallback, and record re-encryption."""

    def __init__(self, key_provider: Optional[KeyProvider] = None):
        self.key_provider = key_provider or EnvironmentKeyProvider()

    def encrypt(self, plaintext: str, key_version: Optional[str] = None) -> str:
        """Encrypts plaintext and prepends the key version prefix (e.g. 'v1:<token>')."""
        if not plaintext:
            return ""

        active_version, active_key = self.key_provider.get_active_key()
        target_version = key_version or active_version
        target_key = self.key_provider.get_key(target_version) or active_key

        f = Fernet(target_key)
        token = f.encrypt(plaintext.encode("utf-8")).decode("utf-8")
        return f"{target_version}:{token}"

    def decrypt(self, ciphertext: str) -> str:
        """Decrypts versioned or legacy unversioned ciphertexts using appropriate key."""
        if not ciphertext:
            return ""

        # Check if version prefix exists (e.g. "v1:gAAAA...")
        if ":" in ciphertext:
            version, token = ciphertext.split(":", 1)
            key = self.key_provider.get_key(version)
            if key:
                try:
                    f = Fernet(key)
                    return f.decrypt(token.encode("utf-8")).decode("utf-8")
                except InvalidToken:
                    pass

        # Fallback 1: Try active key on raw ciphertext or token
        raw_token = ciphertext.split(":", 1)[1] if ":" in ciphertext else ciphertext
        active_version, active_key = self.key_provider.get_active_key()
        try:
            f = Fernet(active_key)
            return f.decrypt(raw_token.encode("utf-8")).decode("utf-8")
        except InvalidToken:
            pass

        # Fallback 2: Try all available key versions
        for ver in self.key_provider.list_key_versions():
            if ver == active_version:
                continue
            k = self.key_provider.get_key(ver)
            if k:
                try:
                    f = Fernet(k)
                    return f.decrypt(raw_token.encode("utf-8")).decode("utf-8")
                except InvalidToken:
                    continue

        raise ValueError("Failed to decrypt ciphertext: invalid token or missing key version.")

    def re_encrypt(self, ciphertext: str) -> Tuple[str, bool]:
        """Re-encrypts ciphertext using the latest active key version if outdated."""
        if not ciphertext:
            return "", False

        active_version, _ = self.key_provider.get_active_key()
        current_version = ciphertext.split(":", 1)[0] if ":" in ciphertext else None

        if current_version == active_version:
            return ciphertext, False  # Already on latest key version

        plaintext = self.decrypt(ciphertext)
        new_ciphertext = self.encrypt(plaintext)
        return new_ciphertext, True
