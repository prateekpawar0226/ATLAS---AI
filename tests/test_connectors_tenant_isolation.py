"""Comprehensive cross-tenant IDOR attack matrix for connectors and external integrations."""

import pytest
from app.auth.password import password_hasher
from app.connectors.exceptions import ConnectorNotFoundError, ConnectorPermissionError
from app.connectors.permissions import ConnectorCapability
from app.connectors.service import connector_service
from app.connectors.audit import connector_audit_service
from app.models.connector import ConnectorConnection, EmployeeConnectorPermission
from app.models.employee import Employee
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.user import User


@pytest.fixture
def multi_tenant_connector_setup(db_session):
    """Provisions two completely isolated organizations (Org A and Org B) with employees and connectors."""
    # Org A
    user_a = User(
        email="owner_a@orga.com",
        password_hash=password_hasher.hash_password("PassA123!"),
        display_name="Owner A",
        status="ACTIVE",
    )
    org_a = Organization(name="Tenant Org A", slug="tenant-org-a", status="ACTIVE")
    db_session.add_all([user_a, org_a])
    db_session.flush()

    mem_a = Membership(organization_id=org_a.id, user_id=user_a.id, role="OWNER", status="ACTIVE")
    emp_a = Employee(
        name="Agent Alpha",
        role="HR Agent",
        responsibilities="Assist Org A",
        system_instructions="Only help Org A.",
        status="active",
        organization_id=org_a.id,
    )
    db_session.add_all([mem_a, emp_a])
    db_session.flush()

    conn_a = connector_service.create_connection(
        db=db_session,
        organization_id=org_a.id,
        connector_type="google_drive",
        display_name="Org A Google Drive",
        credentials={"access_token": "secret_token_a"},
        user_id=user_a.id,
    )

    # Org B
    user_b = User(
        email="owner_b@orgb.com",
        password_hash=password_hasher.hash_password("PassB123!"),
        display_name="Owner B",
        status="ACTIVE",
    )
    org_b = Organization(name="Tenant Org B", slug="tenant-org-b", status="ACTIVE")
    db_session.add_all([user_b, org_b])
    db_session.flush()

    mem_b = Membership(organization_id=org_b.id, user_id=user_b.id, role="OWNER", status="ACTIVE")
    emp_b = Employee(
        name="Agent Beta",
        role="Finance Agent",
        responsibilities="Assist Org B",
        system_instructions="Only help Org B.",
        status="active",
        organization_id=org_b.id,
    )
    db_session.add_all([mem_b, emp_b])
    db_session.flush()

    conn_b = connector_service.create_connection(
        db=db_session,
        organization_id=org_b.id,
        connector_type="slack",
        display_name="Org B Confidential Slack",
        credentials={"access_token": "secret_token_b_confidential"},
        user_id=user_b.id,
    )
    db_session.commit()

    return {
        "org_a": org_a,
        "user_a": user_a,
        "emp_a": emp_a,
        "conn_a": conn_a,
        "org_b": org_b,
        "user_b": user_b,
        "emp_b": emp_b,
        "conn_b": conn_b,
    }


def test_cross_tenant_connection_lookup_blocked(db_session, multi_tenant_connector_setup):
    """ATTACK: User A queries Connector Connection B belonging to Organization B."""
    setup = multi_tenant_connector_setup
    conn_b_id = setup["conn_b"].id
    org_a_id = setup["org_a"].id

    # Lookup under Org A context returns None
    retrieved = connector_service.get_connection(db=db_session, connection_id=conn_b_id, organization_id=org_a_id)
    assert retrieved is None

    # Listing connections for Org A never returns Org B connections
    connections_a = connector_service.list_connections(db=db_session, organization_id=org_a_id)
    assert not any(c.id == conn_b_id for c in connections_a)


def test_cross_tenant_connection_mutation_blocked(db_session, multi_tenant_connector_setup):
    """ATTACK: User A attempts to update, disconnect, or delete Connector B."""
    setup = multi_tenant_connector_setup
    conn_b_id = setup["conn_b"].id
    org_a_id = setup["org_a"].id

    # Update attempt
    with pytest.raises(ConnectorNotFoundError, match="not found in this organization"):
        connector_service.update_connection(
            db=db_session,
            connection_id=conn_b_id,
            organization_id=org_a_id,
            display_name="Hacked Name",
        )

    # Disconnect attempt
    with pytest.raises(ConnectorNotFoundError, match="not found in this organization"):
        connector_service.disconnect_connection(
            db=db_session,
            connection_id=conn_b_id,
            organization_id=org_a_id,
        )

    # Delete attempt
    with pytest.raises(ConnectorNotFoundError, match="not found in this organization"):
        connector_service.delete_connection(
            db=db_session,
            connection_id=conn_b_id,
            organization_id=org_a_id,
        )


def test_cross_tenant_permission_assignment_blocked(db_session, multi_tenant_connector_setup):
    """ATTACK: User A attempts to assign Connection B to Employee A."""
    setup = multi_tenant_connector_setup
    conn_b_id = setup["conn_b"].id
    org_a_id = setup["org_a"].id
    emp_a_id = setup["emp_a"].id

    with pytest.raises(ConnectorNotFoundError, match="not found in this organization"):
        connector_service.assign_employee_permission(
            db=db_session,
            organization_id=org_a_id,
            employee_id=emp_a_id,
            connector_connection_id=conn_b_id,
            capability=ConnectorCapability.SLACK_MESSAGES_SEARCH.value,
        )


def test_cross_tenant_capability_execution_blocked(db_session, multi_tenant_connector_setup):
    """ATTACK: Employee A attempts to execute Connection B capability."""
    setup = multi_tenant_connector_setup
    emp_a_id = setup["emp_a"].id
    org_a_id = setup["org_a"].id

    with pytest.raises(ConnectorPermissionError, match="not authorized"):
        connector_service.execute_capability(
            db=db_session,
            organization_id=org_a_id,
            employee_id=emp_a_id,
            capability=ConnectorCapability.SLACK_MESSAGES_SEARCH.value,
            params={"query": "payroll"},
        )


def test_cross_tenant_audit_logs_isolated(db_session, multi_tenant_connector_setup):
    """ATTACK: User A inspects audit logs expecting to see events from Organization B."""
    setup = multi_tenant_connector_setup
    org_a_id = setup["org_a"].id
    org_b_id = setup["org_b"].id

    # Record event in Org B
    connector_audit_service.record_event(
        db=db_session,
        organization_id=org_b_id,
        connector_connection_id=setup["conn_b"].id,
        connector_type="slack",
        capability="slack.messages.search",
        action="EXECUTE",
        status="SUCCESS",
        details={"query": "Confidential M&A discussion"},
    )

    # Listing audit events for Org A must NOT include Org B event
    events_a = connector_audit_service.list_events(db=db_session, organization_id=org_a_id)
    assert not any(e.organization_id == org_b_id for e in events_a)
