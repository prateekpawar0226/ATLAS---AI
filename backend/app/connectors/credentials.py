"""CredentialStore abstraction providing authenticated symmetric encryption at rest for connector credentials."""

import base64
import hashlib
import json
from typing import Any, Dict, Optional
from cryptography.fernet import Fernet, InvalidToken
from app.core.config import settings
from app.connectors.exceptions import ConnectorAuthError


class CredentialStore:
    """Handles secure encryption, decryption, and storage abstraction for OAuth and API credentials."""

    def __init__(self, raw_key: Optional[str] = None):
        key = raw_key or settings.CONNECTOR_ENCRYPTION_KEY
        self._fernet = self._init_fernet(key)

    @staticmethod
    def _init_fernet(key_str: str) -> Fernet:
        """Initializes a valid Fernet cipher, deriving a 32-byte urlsafe base64 key if needed."""
        try:
            # Check if it's already a valid 32-byte urlsafe base64 Fernet key
            decoded = base64.urlsafe_b64decode(key_str.encode("utf-8"))
            if len(decoded) == 32:
                return Fernet(key_str.encode("utf-8"))
        except Exception:
            pass

        # Derive a deterministic 32-byte key via SHA-256
        hashed = hashlib.sha256(key_str.encode("utf-8")).digest()
        urlsafe_key = base64.urlsafe_b64encode(hashed)
        return Fernet(urlsafe_key)

    def encrypt_credentials(self, credentials_dict: Dict[str, Any]) -> str:
        """Serializes and symmetrically encrypts a dictionary of credentials into a safe string."""
        if not credentials_dict:
            return ""
        json_payload = json.dumps(credentials_dict, separators=(",", ":"))
        encrypted_bytes = self._fernet.encrypt(json_payload.encode("utf-8"))
        return encrypted_bytes.decode("utf-8")

    def decrypt_credentials(self, encrypted_str: Optional[str]) -> Dict[str, Any]:
        """Decrypts and deserializes an encrypted credentials string back into a dictionary."""
        if not encrypted_str:
            return {}
        try:
            decrypted_bytes = self._fernet.decrypt(encrypted_str.encode("utf-8"))
            return json.loads(decrypted_bytes.decode("utf-8"))
        except (InvalidToken, json.JSONDecodeError) as e:
            raise ConnectorAuthError(f"Failed to decrypt connector credentials: {str(e)}")


# Singleton instance
credential_store = CredentialStore()
