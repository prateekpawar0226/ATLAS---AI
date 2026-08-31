"""Token service for JWT access tokens and secure refresh token hashing."""

import base64
import hashlib
import hmac
import json
import secrets
import time
import uuid
from datetime import datetime, timezone, timedelta
from typing import Any, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.refresh_token import RefreshToken


class TokenError(Exception):
    """Base exception for token errors."""
    pass


class TokenExpiredError(TokenError):
    """Raised when an access or refresh token has expired."""
    pass


class InvalidTokenError(TokenError):
    """Raised when a token signature or payload is invalid."""
    pass


class TokenService:
    """Handles JWT access token generation/verification and revocable refresh token state."""

    @staticmethod
    def _base64url_encode(data: bytes) -> str:
        return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

    @staticmethod
    def _base64url_decode(data_str: str) -> bytes:
        rem = len(data_str) % 4
        if rem > 0:
            data_str += "=" * (4 - rem)
        return base64.urlsafe_b64decode(data_str.encode("ascii"))

    @classmethod
    def create_access_token(
        cls,
        user_id: str,
        extra_claims: Optional[Dict[str, Any]] = None,
        expires_delta: Optional[int] = None,
    ) -> str:
        """Creates a signed HMAC-SHA256 JWT access token."""
        header = {"alg": settings.JWT_ALGORITHM, "typ": "JWT"}
        now = int(time.time())
        exp = now + (expires_delta if expires_delta is not None else (settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60))

        payload: Dict[str, Any] = {
            "sub": user_id,
            "jti": str(uuid.uuid4()),
            "iat": now,
            "exp": exp,
            "type": "access",
        }
        if extra_claims:
            payload.update(extra_claims)

        encoded_header = cls._base64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
        encoded_payload = cls._base64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
        signing_input = f"{encoded_header}.{encoded_payload}".encode("utf-8")

        signature = hmac.new(
            settings.JWT_SECRET_KEY.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()
        encoded_signature = cls._base64url_encode(signature)

        return f"{encoded_header}.{encoded_payload}.{encoded_signature}"

    @classmethod
    def verify_access_token(cls, token: str) -> Dict[str, Any]:
        """Verifies a JWT access token's signature and expiration time."""
        if not token or token.count(".") != 2:
            raise InvalidTokenError("Malformed JWT token format.")

        parts = token.split(".")
        encoded_header, encoded_payload, encoded_signature = parts[0], parts[1], parts[2]

        # Verify signature
        signing_input = f"{encoded_header}.{encoded_payload}".encode("utf-8")
        expected_sig = hmac.new(
            settings.JWT_SECRET_KEY.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()

        try:
            actual_sig = cls._base64url_decode(encoded_signature)
        except Exception:
            raise InvalidTokenError("Invalid token signature encoding.")

        if not hmac.compare_digest(actual_sig, expected_sig):
            raise InvalidTokenError("Invalid token signature.")

        # Decode payload
        try:
            payload_bytes = cls._base64url_decode(encoded_payload)
            payload = json.loads(payload_bytes.decode("utf-8"))
        except Exception:
            raise InvalidTokenError("Invalid token payload encoding.")

        # Check expiration
        now = int(time.time())
        exp = payload.get("exp")
        if not exp or now > exp:
            raise TokenExpiredError("Access token has expired.")

        if payload.get("type") != "access":
            raise InvalidTokenError("Invalid token type claim.")

        return payload

    @staticmethod
    def hash_refresh_token(raw_token: str) -> str:
        """Computes SHA-256 fingerprint of a raw refresh token."""
        return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()

    @classmethod
    def create_refresh_token(cls, db: Session, user_id: str) -> Tuple[str, RefreshToken]:
        """Generates a secure random refresh token and persists its SHA-256 fingerprint in the database."""
        raw_token = secrets.token_urlsafe(32)
        token_hash = cls.hash_refresh_token(raw_token)
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)

        token_record = RefreshToken(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
        )
        db.add(token_record)
        db.commit()
        db.refresh(token_record)
        return raw_token, token_record

    @classmethod
    def rotate_refresh_token(cls, db: Session, raw_token: str) -> Tuple[str, str, str]:
        """Validates existing refresh token, revokes it, and issues new access and refresh tokens."""
        token_hash = cls.hash_refresh_token(raw_token)
        record = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()

        if not record or not record.is_active:
            raise InvalidTokenError("Refresh token is invalid, expired, or revoked.")

        # Revoke old token
        record.revoked_at = datetime.now(timezone.utc)
        db.commit()

        # Issue new token pair
        new_raw_refresh, _ = cls.create_refresh_token(db, record.user_id)
        new_access_token = cls.create_access_token(record.user_id)
        return record.user_id, new_access_token, new_raw_refresh

    @classmethod
    def revoke_refresh_token(cls, db: Session, raw_token: str) -> bool:
        """Revokes an active refresh token on logout."""
        token_hash = cls.hash_refresh_token(raw_token)
        record = db.query(RefreshToken).filter(RefreshToken.token_hash == token_hash).first()
        if record and record.revoked_at is None:
            record.revoked_at = datetime.now(timezone.utc)
            db.commit()
            return True
        return False


token_service = TokenService()


def create_access_token(data: Dict[str, Any], extra_claims: Optional[Dict[str, Any]] = None) -> str:
    """Helper wrapper for create_access_token accepting data dictionary with sub."""
    user_id = data.get("sub", "")
    claims = {k: v for k, v in data.items() if k != "sub"}
    if extra_claims:
        claims.update(extra_claims)
    return token_service.create_access_token(user_id=user_id, extra_claims=claims)


def hash_token(raw: str) -> str:
    """Helper wrapper for hash_refresh_token."""
    return token_service.hash_refresh_token(raw)

