"""Tests for organization management and membership endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.models.organization import Organization
from app.models.membership import Membership


def test_list_and_create_organization(client: TestClient, auth_headers, auth_user):
    """Test listing user's organizations and creating a new one."""
    # 1. List initial orgs
    res = client.get("/api/v1/organizations", headers=auth_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 1

    # 2. Create new org
    create_res = client.post(
        "/api/v1/organizations",
        headers=auth_headers,
        json={"name": "Second Enterprise Org"},
    )
    assert create_res.status_code == 201
    new_org = create_res.json()
    assert new_org["name"] == "Second Enterprise Org"
    assert new_org["role"] == "OWNER"

    # 3. List again - should include both
    list_res = client.get("/api/v1/organizations", headers=auth_headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] >= 2


def test_organization_member_management(client: TestClient, auth_headers, auth_org):
    """Test adding, listing, updating, and removing organization members."""
    org_id = auth_org.id

    # 1. Add new member
    add_res = client.post(
        f"/api/v1/organizations/{org_id}/members",
        headers=auth_headers,
        json={"email": "colleague@atlas.local", "role": "MEMBER"},
    )
    assert add_res.status_code == 201
    member_data = add_res.json()
    assert member_data["email"] == "colleague@atlas.local"
    assert member_data["role"] == "MEMBER"
    target_user_id = member_data["user_id"]

    # 2. List members
    list_res = client.get(f"/api/v1/organizations/{org_id}/members", headers=auth_headers)
    assert list_res.status_code == 200
    assert list_res.json()["total"] >= 2

    # 3. Update member role to ADMIN
    patch_res = client.patch(
        f"/api/v1/organizations/{org_id}/members/{target_user_id}",
        headers=auth_headers,
        json={"role": "ADMIN"},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["role"] == "ADMIN"

    # 4. Remove member
    del_res = client.delete(
        f"/api/v1/organizations/{org_id}/members/{target_user_id}",
        headers=auth_headers,
    )
    assert del_res.status_code == 200
    assert del_res.json()["removed"] is True
