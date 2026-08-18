"""Unit tests for KeyProvider, versioned encryption, and key rotation fallback."""

import pytest
import base64
from app.security.encryption.key_provider import KeyProvider, EnvironmentKeyProvider
from app.security.encryption.rotation import KeyRotationService


class MockMultiVersionKeyProvider(KeyProvider):
    def __init__(self):
        self.v1_key = base64.urlsafe_b64encode(b"1" * 32)
        self.v2_key = base64.urlsafe_b64encode(b"2" * 32)
        self.keys = {
            "v1": self.v1_key,
            "v2": self.v2_key,
        }
        self.active_version = "v2"

    def get_active_key(self):
        return self.active_version, self.keys[self.active_version]

    def get_key(self, version: str):
        return self.keys.get(version)

    def list_key_versions(self):
        return list(self.keys.keys())


def test_key_rotation_service_encrypt_and_decrypt():
    """Verifies that KeyRotationService produces version-prefixed ciphertexts and decrypts cleanly."""
    provider = MockMultiVersionKeyProvider()
    svc = KeyRotationService(provider)

    plaintext = "sensitive-connector-api-token-xyz"
    ciphertext = svc.encrypt(plaintext)

    assert ciphertext.startswith("v2:")
    decrypted = svc.decrypt(ciphertext)
    assert decrypted == plaintext


def test_key_rotation_fallback_decryption():
    """Verifies that records encrypted with legacy key version (v1) decrypt using active v2 provider."""
    provider = MockMultiVersionKeyProvider()
    svc = KeyRotationService(provider)

    plaintext = "legacy-encrypted-credential"
    # Encrypt explicitly with v1
    v1_ciphertext = svc.encrypt(plaintext, key_version="v1")
    assert v1_ciphertext.startswith("v1:")

    # Decrypt with provider whose active version is v2
    decrypted = svc.decrypt(v1_ciphertext)
    assert decrypted == plaintext


def test_re_encrypt_outdated_ciphertexts():
    """Verifies that re_encrypt upgrades legacy versioned ciphertexts to the latest active key version."""
    provider = MockMultiVersionKeyProvider()
    svc = KeyRotationService(provider)

    plaintext = "oauth-refresh-secret"
    v1_ciphertext = svc.encrypt(plaintext, key_version="v1")
    assert v1_ciphertext.startswith("v1:")

    new_ciphertext, changed = svc.re_encrypt(v1_ciphertext)
    assert changed is True
    assert new_ciphertext.startswith("v2:")
    assert svc.decrypt(new_ciphertext) == plaintext

    # Re-encrypting already updated ciphertext should be a no-op
    re_run_ciphertext, changed_2 = svc.re_encrypt(new_ciphertext)
    assert changed_2 is False
    assert re_run_ciphertext == new_ciphertext
