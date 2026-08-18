"""Tests for capability-based permissions, employee assignment gates, and execution enforcement."""

import pytest
from app.connectors.exceptions import ConnectorPermissionError, ConnectorUnavailableError
from app.connectors.permissions import ConnectorCapability
from app.connectors.service import connector_service
from app.models.connector import ConnectorConnection, EmployeeConnectorPermission
from app.models.employee import Employee


@pytest.fixture
def connector_test_setup(db_session, auth_org, auth_user):
    """Sets up an organization with a Google Drive connection and an AI Employee."""
    emp = Employee(
        name="Atlas Operations Agent",
        role="Operations Assistant",
        responsibilities="Help team with files and schedules",
        system_instructions="Only access authorized tools and documents.",
        status="active",
        organization_id=auth_org.id,
    )
    db_session.add(emp)
    db_session.commit()
    db_session.refresh(emp)

    conn = connector_service.create_connection(
        db=db_session,
        organization_id=auth_org.id,
        connector_type="google_drive",
        display_name="Operations Drive",
        credentials={"access_token": "mock_token_123"},
        user_id=auth_user.id,
    )

    return {
        "org": auth_org,
        "user": auth_user,
        "emp": emp,
        "conn": conn,
    }


def test_authorized_capability_execution(db_session, connector_test_setup):
    """Verify employee can execute a granted capability."""
    setup = connector_test_setup

    # Assign capability: google_drive.files.search
    connector_service.assign_employee_permission(
        db=db_session,
        organization_id=setup["org"].id,
        employee_id=setup["emp"].id,
        connector_connection_id=setup["conn"].id,
        capability=ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
        enabled=True,
    )

    # Execute capability
    res = connector_service.execute_capability(
        db=db_session,
        organization_id=setup["org"].id,
        employee_id=setup["emp"].id,
        capability=ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
        params={"query": "Financial"},
    )
    assert res is not None
    assert res.total_count >= 1


def test_unauthorized_capability_blocked(db_session, connector_test_setup):
    """Verify employee without capability grant is strictly blocked from executing it."""
    setup = connector_test_setup

    # Only assign search
    connector_service.assign_employee_permission(
        db=db_session,
        organization_id=setup["org"].id,
        employee_id=setup["emp"].id,
        connector_connection_id=setup["conn"].id,
        capability=ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
        enabled=True,
    )

    # Attempt to execute get (which was NOT granted)
    with pytest.raises(ConnectorPermissionError, match="not authorized to execute capability"):
        connector_service.execute_capability(
            db=db_session,
            organization_id=setup["org"].id,
            employee_id=setup["emp"].id,
            capability=ConnectorCapability.GOOGLE_DRIVE_FILES_GET.value,
            params={"file_id": "ext-file-101"},
        )


def test_disabled_capability_blocked(db_session, connector_test_setup):
    """Verify disabled capability assignment blocks execution."""
    setup = connector_test_setup

    # Assign disabled capability
    connector_service.assign_employee_permission(
        db=db_session,
        organization_id=setup["org"].id,
        employee_id=setup["emp"].id,
        connector_connection_id=setup["conn"].id,
        capability=ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
        enabled=False,
    )

    with pytest.raises(ConnectorPermissionError, match="not authorized to execute capability"):
        connector_service.execute_capability(
            db=db_session,
            organization_id=setup["org"].id,
            employee_id=setup["emp"].id,
            capability=ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
            params={"query": "test"},
        )


def test_disconnected_connection_blocked(db_session, connector_test_setup):
    """Verify disconnected connector cannot be queried."""
    setup = connector_test_setup

    # Assign capability
    connector_service.assign_employee_permission(
        db=db_session,
        organization_id=setup["org"].id,
        employee_id=setup["emp"].id,
        connector_connection_id=setup["conn"].id,
        capability=ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
        enabled=True,
    )

    # Disconnect
    connector_service.disconnect_connection(
        db=db_session,
        connection_id=setup["conn"].id,
        organization_id=setup["org"].id,
    )

    with pytest.raises(ConnectorUnavailableError, match="is currently DISCONNECTED"):
        connector_service.execute_capability(
            db=db_session,
            organization_id=setup["org"].id,
            employee_id=setup["emp"].id,
            capability=ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
            params={"query": "test"},
        )
