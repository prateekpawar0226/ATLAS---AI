"""Tests for OAuth2 state management, anti-CSRF verification, and redirect protection."""

from datetime import datetime, timedelta, timezone
import pytest
from app.connectors.exceptions import ConnectorAuthError
from app.connectors.oauth import oauth_state_manager
from app.models.connector import OAuthState


def test_oauth_state_creation_and_successful_consumption(db_session, auth_org, auth_user):
    """Verify standard OAuth authorization state lifecycle."""
    state = oauth_state_manager.create_state(
        db=db_session,
        organization_id=auth_org.id,
        user_id=auth_user.id,
        connector_type="google_drive",
        redirect_uri="https://atlas.local/api/v1/connectors/google_drive/oauth/callback",
    )
    assert state.state_token is not None
    assert len(state.state_token) >= 32
    assert state.used_at is None

    # Validate and consume
    consumed = oauth_state_manager.validate_and_consume_state(
        db=db_session,
        state_token=state.state_token,
        expected_connector_type="google_drive",
        expected_redirect_uri="https://atlas.local/api/v1/connectors/google_drive/oauth/callback",
    )
    assert consumed.used_at is not None

    # Second consumption attempt should be rejected (anti-replay)
    with pytest.raises(ConnectorAuthError, match="already been consumed"):
        oauth_state_manager.validate_and_consume_state(
            db=db_session,
            state_token=state.state_token,
            expected_connector_type="google_drive",
        )


def test_oauth_state_expired_rejection(db_session, auth_org, auth_user):
    """Verify expired OAuth states cannot be consumed."""
    state = oauth_state_manager.create_state(
        db=db_session,
        organization_id=auth_org.id,
        user_id=auth_user.id,
        connector_type="slack",
        redirect_uri="https://atlas.local/oauth/callback",
    )
    # Manually expire state
    state.expires_at = datetime.now(timezone.utc) - timedelta(minutes=5)
    db_session.commit()

    with pytest.raises(ConnectorAuthError, match="expired"):
        oauth_state_manager.validate_and_consume_state(
            db=db_session,
            state_token=state.state_token,
            expected_connector_type="slack",
        )


def test_oauth_state_connector_mismatch(db_session, auth_org, auth_user):
    """Verify token created for Google Drive cannot be exchanged for Slack callback."""
    state = oauth_state_manager.create_state(
        db=db_session,
        organization_id=auth_org.id,
        user_id=auth_user.id,
        connector_type="google_drive",
        redirect_uri="https://atlas.local/oauth/callback",
    )

    with pytest.raises(ConnectorAuthError, match="connector mismatch"):
        oauth_state_manager.validate_and_consume_state(
            db=db_session,
            state_token=state.state_token,
            expected_connector_type="slack",
        )


def test_oauth_redirect_uri_tampering_rejection(db_session, auth_org, auth_user):
    """Verify callback with altered redirect URI is rejected."""
    state = oauth_state_manager.create_state(
        db=db_session,
        organization_id=auth_org.id,
        user_id=auth_user.id,
        connector_type="microsoft_graph",
        redirect_uri="https://atlas.local/trusted/callback",
    )

    with pytest.raises(ConnectorAuthError, match="redirect URI mismatch"):
        oauth_state_manager.validate_and_consume_state(
            db=db_session,
            state_token=state.state_token,
            expected_connector_type="microsoft_graph",
            expected_redirect_uri="https://evil-attacker.com/callback",
        )
