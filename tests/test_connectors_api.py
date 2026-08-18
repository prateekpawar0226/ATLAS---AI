"""Integration tests for Connectors REST API endpoints."""

import pytest
from fastapi.testclient import TestClient
from app.auth.tokens import token_service
from app.connectors.permissions import ConnectorCapability
from app.models.employee import Employee


@pytest.fixture
def auth_headers(auth_user, auth_org):
    """Generates valid JWT bearer authorization headers for the test organization."""
    token = token_service.create_access_token(
        user_id=auth_user.id,
        extra_claims={
            "org_id": auth_org.id,
            "role": "OWNER",
        },
    )
    return {
        "Authorization": f"Bearer {token}",
        "X-Organization-ID": auth_org.id,
    }


def test_connector_catalog_endpoints(client: TestClient):
    """Test connector discovery catalog and capabilities inspection."""
    # List all
    res = client.get("/api/v1/connectors")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] >= 4
    types = [item["connector_type"] for item in data["items"]]
    assert "google_drive" in types
    assert "slack" in types

    # Get single
    res_single = client.get("/api/v1/connectors/google_drive")
    assert res_single.status_code == 200
    assert res_single.json()["display_name"] == "Google Drive"

    # Get capabilities
    res_caps = client.get("/api/v1/connectors/google_drive/capabilities")
    assert res_caps.status_code == 200
    assert ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value in res_caps.json()


def test_organization_connector_crud_and_health(client: TestClient, auth_headers, auth_org):
    """Test full CRUD lifecycle and health checking of an organization connector connection."""
    org_id = auth_org.id

    # 1. Create connection
    create_payload = {
        "connector_type": "google_drive",
        "display_name": "Executive Drive Folder",
        "credentials": {"access_token": "mock_api_token"},
        "external_account_id": "exec@company.com",
    }
    res = client.post(f"/api/v1/organizations/{org_id}/connectors", json=create_payload, headers=auth_headers)
    assert res.status_code == 201
    conn_data = res.json()
    conn_id = conn_data["id"]
    assert conn_data["display_name"] == "Executive Drive Folder"
    assert conn_data["status"] == "CONNECTED"
    assert "credentials" not in conn_data  # Zero plaintext credential exposure

    # 2. List connections
    res_list = client.get(f"/api/v1/organizations/{org_id}/connectors", headers=auth_headers)
    assert res_list.status_code == 200
    assert res_list.json()["total"] >= 1

    # 3. Get single connection
    res_get = client.get(f"/api/v1/organizations/{org_id}/connectors/{conn_id}", headers=auth_headers)
    assert res_get.status_code == 200
    assert res_get.json()["id"] == conn_id

    # 4. Health check
    res_health = client.post(f"/api/v1/organizations/{org_id}/connectors/{conn_id}/health", headers=auth_headers)
    assert res_health.status_code == 200
    assert res_health.json()["is_healthy"] is True

    # 5. Update
    patch_payload = {"display_name": "Updated Executive Drive"}
    res_patch = client.patch(f"/api/v1/organizations/{org_id}/connectors/{conn_id}", json=patch_payload, headers=auth_headers)
    assert res_patch.status_code == 200
    assert res_patch.json()["display_name"] == "Updated Executive Drive"

    # 6. Disconnect
    res_disc = client.post(f"/api/v1/organizations/{org_id}/connectors/{conn_id}/disconnect", headers=auth_headers)
    assert res_disc.status_code == 200
    assert res_disc.json()["status"] == "DISCONNECTED"

    # 7. Audit log listing
    res_audit = client.get(f"/api/v1/organizations/{org_id}/connectors/audit", headers=auth_headers)
    assert res_audit.status_code == 200
    assert res_audit.json()["total"] >= 1

    # 8. Delete
    res_del = client.delete(f"/api/v1/organizations/{org_id}/connectors/{conn_id}", headers=auth_headers)
    assert res_del.status_code == 200
    assert res_del.json()["deleted"] is True


def test_oauth_flow_endpoints(client: TestClient, auth_headers, auth_org):
    """Test OAuth initiation and callback endpoints."""
    org_id = auth_org.id

    # Start OAuth
    res_start = client.get(f"/api/v1/connectors/slack/oauth/start?org_id={org_id}", headers=auth_headers)
    assert res_start.status_code == 200
    start_data = res_start.json()
    assert "state_token" in start_data
    state_token = start_data["state_token"]

    # Callback
    res_cb = client.get(f"/api/v1/connectors/slack/oauth/callback?code=mock_code_123&state={state_token}")
    assert res_cb.status_code == 200
    cb_data = res_cb.json()
    assert cb_data["status"] == "CONNECTED"
    assert cb_data["connector_type"] == "slack"


def test_employee_connector_permissions_api(client: TestClient, db_session, auth_headers, auth_org, auth_user):
    """Test assigning, listing, updating, and revoking employee connector capabilities via REST API."""
    org_id = auth_org.id

    emp = Employee(
        name="Files Assistant",
        role="Assistant",
        responsibilities="Look up files",
        system_instructions="Follow rules",
        status="active",
        organization_id=org_id,
    )
    db_session.add(emp)
    db_session.commit()
    db_session.refresh(emp)

    # Provision connection
    create_payload = {
        "connector_type": "google_drive",
        "display_name": "Shared Drive",
        "credentials": {"access_token": "mock_tok"},
    }
    conn_res = client.post(f"/api/v1/organizations/{org_id}/connectors", json=create_payload, headers=auth_headers)
    conn_id = conn_res.json()["id"]

    # 1. Assign capability
    perm_payload = {
        "connector_connection_id": conn_id,
        "capability": ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
        "enabled": True,
    }
    res_assign = client.post(f"/api/v1/employees/{emp.id}/connectors", json=perm_payload, headers=auth_headers)
    assert res_assign.status_code == 201
    perm_data = res_assign.json()
    perm_id = perm_data["id"]
    assert perm_data["capability"] == ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value
    assert perm_data["enabled"] is True

    # 2. List permissions
    res_list = client.get(f"/api/v1/employees/{emp.id}/connectors", headers=auth_headers)
    assert res_list.status_code == 200
    assert res_list.json()["total"] == 1

    # 3. Toggle permission
    res_patch = client.patch(f"/api/v1/employees/{emp.id}/connectors/{perm_id}", json={"enabled": False}, headers=auth_headers)
    assert res_patch.status_code == 200
    assert res_patch.json()["enabled"] is False

    # 4. Revoke permission
    res_rev = client.delete(f"/api/v1/employees/{emp.id}/connectors/{perm_id}", headers=auth_headers)
    assert res_rev.status_code == 200
    assert res_rev.json()["revoked"] is True
