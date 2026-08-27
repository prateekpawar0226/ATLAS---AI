"""OAuth2 state management, CSRF protection, and redirect URI validation."""

import secrets
from datetime import datetime, timedelta, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from app.core.config import settings
from app.connectors.exceptions import ConnectorAuthError
from app.models.connector import OAuthState


class OAuthStateManager:
    """Manages secure, short-lived OAuth authorization state nonces."""

    @classmethod
    def create_state(
        cls,
        db: Session,
        organization_id: str,
        user_id: str,
        connector_type: str,
        redirect_uri: str,
        scopes: Optional[List[str]] = None,
    ) -> OAuthState:
        """Generates a cryptographically strong, ephemeral OAuth state record."""
        state_token = secrets.token_urlsafe(32)
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.OAUTH_STATE_EXPIRE_MINUTES)

        oauth_state = OAuthState(
            organization_id=organization_id,
            user_id=user_id,
            connector_type=connector_type,
            state_token=state_token,
            redirect_uri=redirect_uri,
            scopes=scopes or [],
            expires_at=expires_at,
            created_at=datetime.now(timezone.utc),
        )
        db.add(oauth_state)
        db.commit()
        db.refresh(oauth_state)
        return oauth_state

    @classmethod
    def validate_and_consume_state(
        cls,
        db: Session,
        state_token: str,
        expected_connector_type: str,
        expected_redirect_uri: Optional[str] = None,
    ) -> OAuthState:
        """Validates the state nonce against CSRF, expiration, and replay attacks."""
        oauth_state = (
            db.query(OAuthState)
            .filter(OAuthState.state_token == state_token)
            .first()
        )
        if not oauth_state:
            raise ConnectorAuthError("Invalid or unknown OAuth state token")

        if oauth_state.used_at is not None:
            raise ConnectorAuthError("OAuth state token has already been consumed (replay attempt blocked)")

        # Verify expiration
        now = datetime.now(timezone.utc)
        expires_at = oauth_state.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        if now > expires_at:
            raise ConnectorAuthError("OAuth state token has expired")

        if oauth_state.connector_type != expected_connector_type:
            raise ConnectorAuthError(
                f"OAuth state connector mismatch: expected {expected_connector_type}, got {oauth_state.connector_type}"
            )

        if expected_redirect_uri and oauth_state.redirect_uri != expected_redirect_uri:
            raise ConnectorAuthError("OAuth redirect URI mismatch (possible redirect tampering)")

        # Mark as consumed immediately
        oauth_state.used_at = now
        db.commit()
        db.refresh(oauth_state)
        return oauth_state


oauth_state_manager = OAuthStateManager()
