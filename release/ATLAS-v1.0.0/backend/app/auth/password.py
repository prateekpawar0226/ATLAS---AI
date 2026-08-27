"""Password hashing, verification, and policy enforcement service."""

import hashlib
import hmac
import secrets
from app.core.config import settings


class PasswordPolicyError(ValueError):
    """Raised when a password fails policy criteria."""
    pass


class PasswordHasher:
    """Provides cryptographic password hashing using PBKDF2-HMAC-SHA256."""

    ITERATIONS = 100_000
    ALGORITHM = "sha256"

    @classmethod
    def validate_password_policy(cls, password: str) -> None:
        """Enforces minimum and maximum password length constraints."""
        if not password or not password.strip():
            raise PasswordPolicyError("Password cannot be empty or whitespace only.")
        if len(password) < settings.PASSWORD_MIN_LENGTH:
            raise PasswordPolicyError(
                f"Password must be at least {settings.PASSWORD_MIN_LENGTH} characters long."
            )
        if len(password) > settings.PASSWORD_MAX_LENGTH:
            raise PasswordPolicyError(
                f"Password cannot exceed {settings.PASSWORD_MAX_LENGTH} characters."
            )

    @classmethod
    def hash_password(cls, password: str) -> str:
        """Hashes a plaintext password using a cryptographically random salt."""
        cls.validate_password_policy(password)
        salt = secrets.token_bytes(16)
        pwd_hash = hashlib.pbkdf2_hmac(
            cls.ALGORITHM,
            password.encode("utf-8"),
            salt,
            cls.ITERATIONS,
        )
        return f"pbkdf2_sha256${cls.ITERATIONS}${salt.hex()}${pwd_hash.hex()}"

    @classmethod
    def verify_password(cls, password: str, hashed_password: str) -> bool:
        """Verifies a plaintext password against a stored PBKDF2 hash using constant-time comparison."""
        if not password or not hashed_password:
            return False
        try:
            parts = hashed_password.split("$")
            if len(parts) != 4 or parts[0] != "pbkdf2_sha256":
                return False
            iterations = int(parts[1])
            salt = bytes.fromhex(parts[2])
            expected_hash = bytes.fromhex(parts[3])

            computed_hash = hashlib.pbkdf2_hmac(
                cls.ALGORITHM,
                password.encode("utf-8"),
                salt,
                iterations,
            )
            return hmac.compare_digest(computed_hash, expected_hash)
        except Exception:
            return False


password_hasher = PasswordHasher()
get_password_hash = password_hasher.hash_password
verify_password = password_hasher.verify_password

