"""Tests for authentication endpoints, token rotation, and password policies."""

import time
import pytest
from fastapi.testclient import TestClient
from app.auth.tokens import token_service
from app.auth.rate_limiter import auth_rate_limiter
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership


def test_user_registration_success(client: TestClient, db_session):
    """Test successful user registration, workspace creation, and token generation."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "Alice@Company.com",
            "password": "SecurePassword123!",
            "display_name": "Alice Smith",
            "organization_name": "Acme Corp",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["role"] == "OWNER"
    assert data["organization_id"] is not None

    # Check database persistence
    user = db_session.query(User).filter(User.email == "alice@company.com").first()
    assert user is not None
    assert user.display_name == "Alice Smith"
    assert user.password_hash.startswith("pbkdf2_sha256$")
    assert "SecurePassword123!" not in user.password_hash  # Password never plaintext

    org = db_session.query(Organization).filter(Organization.id == data["organization_id"]).first()
    assert org is not None
    assert org.name == "Acme Corp"


def test_registration_duplicate_email_fails(client: TestClient):
    """Test registering with an existing email returns 400."""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "dup@company.com",
            "password": "SecurePassword123!",
            "display_name": "First User",
        },
    )

    dup_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "dup@company.com",
            "password": "SecurePassword123!",
            "display_name": "Duplicate User",
        },
    )
    assert dup_res.status_code == 400
    assert "already exists" in dup_res.json()["detail"]


def test_registration_weak_password_fails(client: TestClient):
    """Test password policy rejects short passwords."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "weak@company.com",
            "password": "short",
            "display_name": "Weak Pwd",
        },
    )
    assert response.status_code == 422  # Pydantic validation error


def test_user_login_success(client: TestClient):
    """Test user login with valid credentials."""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "bob@company.com",
            "password": "BobPassword123!",
            "display_name": "Bob Builder",
        },
    )

    login_res = client.post(
        "/api/v1/auth/login",
        json={
            "email": "Bob@Company.com",
            "password": "BobPassword123!",
        },
    )
    assert login_res.status_code == 200
    data = login_res.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["user_id"] is not None


def test_user_login_invalid_password_fails(client: TestClient):
    """Test login with wrong password returns 401."""
    client.post(
        "/api/v1/auth/register",
        json={
            "email": "charlie@company.com",
            "password": "CharliePassword123!",
            "display_name": "Charlie",
        },
    )

    bad_login = client.post(
        "/api/v1/auth/login",
        json={
            "email": "charlie@company.com",
            "password": "WrongPassword999!",
        },
    )
    assert bad_login.status_code == 401


def test_token_refresh_and_rotation(client: TestClient):
    """Test token refresh rotates the refresh token."""
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "dave@company.com",
            "password": "DavePassword123!",
            "display_name": "Dave",
        },
    )
    init_data = reg.json()
    old_refresh = init_data["refresh_token"]

    # 1. Refresh session
    ref_res = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh},
    )
    assert ref_res.status_code == 200
    new_data = ref_res.json()
    assert "access_token" in new_data
    assert "refresh_token" in new_data
    assert new_data["refresh_token"] != old_refresh

    # 2. Old refresh token should now be revoked and rejected
    old_res = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": old_refresh},
    )
    assert old_res.status_code == 401


def test_logout_revokes_token(client: TestClient):
    """Test logout revokes the active refresh token."""
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "eve@company.com",
            "password": "EvePassword123!",
            "display_name": "Eve",
        },
    )
    refresh_token = reg.json()["refresh_token"]

    logout_res = client.post(
        "/api/v1/auth/logout",
        json={"refresh_token": refresh_token},
    )
    assert logout_res.status_code == 200
    assert logout_res.json()["revoked"] is True

    # Refreshing with revoked token fails
    ref_res = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": refresh_token},
    )
    assert ref_res.status_code == 401


def test_auth_me_profile_retrieval(client: TestClient, auth_headers):
    """Test /auth/me returns authenticated user identity with org memberships."""
    res = client.get("/api/v1/auth/me", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["email"] == "testowner@atlas.local"
    assert data["display_name"] == "Test Owner"
    assert "password_hash" not in data  # Never expose hash
    assert len(data["organizations"]) >= 1
    assert data["organizations"][0]["role"] == "OWNER"


def test_user_profile_update(client: TestClient, auth_headers):
    """Test updating user profile display name via PATCH /users/me."""
    res = client.patch(
        "/api/v1/users/me",
        headers=auth_headers,
        json={"display_name": "Updated Test Owner"},
    )
    assert res.status_code == 200
    assert res.json()["display_name"] == "Updated Test Owner"


def test_login_rate_limiter(client: TestClient):
    """Test rate limiting triggers after maximum login attempts."""
    auth_rate_limiter.reset("login:testclient")
    # Make multiple failed login attempts
    for _ in range(12):
        res = client.post(
            "/api/v1/auth/login",
            json={"email": "ratelimit@test.com", "password": "wrong"},
        )
    # The 11th and 12th should be 429 Too Many Requests
    assert res.status_code == 429
    assert "Rate limit exceeded" in res.json()["detail"]


def test_guest_login_and_profile(client: TestClient):
    """Test 1-click guest login provisions session and works with /auth/me."""
    auth_rate_limiter.reset("guest:testclient")
    res = client.post("/api/v1/auth/guest")
    assert res.status_code == 200
    data = res.json()
    assert data["access_token"]
    assert data["refresh_token"]
    assert data["organization_id"]
    assert data["requires_2fa"] is False

    me_res = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "guest@atlas.os"


def test_owner_auto_provision_login(client: TestClient):
    """Test default owner login succeeds on a fresh database without 2FA blocking."""
    auth_rate_limiter.reset("login:testclient")
    res = client.post(
        "/api/v1/auth/login",
        json={"email": "prateek@atlas.com", "password": "Prateek@atlas0226"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["access_token"]
    assert data["requires_2fa"] is False
    assert data["role"] == "OWNER"

    me_res = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "prateek@atlas.com"
