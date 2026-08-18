"""Tests for user UI/UX preferences endpoints."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.main import app
from app.models.user import User
from app.auth.password import get_password_hash
from app.auth.tokens import create_access_token


def test_user_preferences_get_and_update(db_session: Session, client: TestClient):
    """Tests getting default preferences and updating theme/reduced motion settings."""
    user = User(email="pref_user@example.com", password_hash=get_password_hash("Pass123!"), display_name="Pref User", status="ACTIVE")
    db_session.add(user)
    db_session.commit()

    token = create_access_token({"sub": user.id, "email": user.email})
    headers = {"Authorization": f"Bearer {token}"}

    # 1. Get default preferences
    res = client.get("/api/v1/preferences", headers=headers)
    assert res.status_code == 200
    data = res.json()
    assert data["theme"] == "dark"
    assert data["reduced_motion"] is False

    # 2. Update preferences
    res = client.patch(
        "/api/v1/preferences",
        json={
            "theme": "light",
            "reduced_motion": True,
            "timezone": "America/New_York",
            "tour_completed": True,
        },
        headers=headers,
    )
    assert res.status_code == 200
    updated = res.json()
    assert updated["theme"] == "light"
    assert updated["reduced_motion"] is True
    assert updated["timezone"] == "America/New_York"
    assert updated["tour_completed"] is True
