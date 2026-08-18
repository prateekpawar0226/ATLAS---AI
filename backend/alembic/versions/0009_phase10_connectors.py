"""Phase 10 migration: enterprise integrations, connector connections, permissions, and audit logging

Revision ID: 0009_phase10_connectors
Revises: 0008_phase9_multitenancy_and_auth
Create Date: 2026-08-17 23:30:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0009_phase10_connectors'
down_revision: Union[str, None] = '0008_phase9_multitenancy_and_auth'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. connector_connections table
    op.create_table(
        'connector_connections',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('connector_type', sa.String(50), nullable=False),
        sa.Column('display_name', sa.String(100), nullable=False),
        sa.Column('status', sa.String(30), nullable=False, server_default='CONNECTED'),
        sa.Column('external_account_id', sa.String(100), nullable=True),
        sa.Column('scopes', sa.JSON(), nullable=True),
        sa.Column('encrypted_credentials', sa.Text(), nullable=True),
        sa.Column('created_by_user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('last_health_check_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('health_details', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_connector_connections_organization_id', 'connector_connections', ['organization_id'])
    op.create_index('ix_connector_connections_connector_type', 'connector_connections', ['connector_type'])
    op.create_index('ix_connector_connections_status', 'connector_connections', ['status'])

    # 2. employee_connector_permissions table
    op.create_table(
        'employee_connector_permissions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('employee_id', sa.String(36), sa.ForeignKey('employees.id', ondelete='CASCADE'), nullable=False),
        sa.Column('connector_connection_id', sa.String(36), sa.ForeignKey('connector_connections.id', ondelete='CASCADE'), nullable=False),
        sa.Column('capability', sa.String(100), nullable=False),
        sa.Column('enabled', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('employee_id', 'connector_connection_id', 'capability', name='uq_emp_conn_cap'),
    )
    op.create_index('ix_emp_conn_perms_org_id', 'employee_connector_permissions', ['organization_id'])
    op.create_index('ix_emp_conn_perms_emp_id', 'employee_connector_permissions', ['employee_id'])
    op.create_index('ix_emp_conn_perms_conn_id', 'employee_connector_permissions', ['connector_connection_id'])
    op.create_index('ix_emp_conn_perms_capability', 'employee_connector_permissions', ['capability'])

    # 3. connector_audit_events table
    op.create_table(
        'connector_audit_events',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('employee_id', sa.String(36), sa.ForeignKey('employees.id', ondelete='SET NULL'), nullable=True),
        sa.Column('connector_connection_id', sa.String(36), sa.ForeignKey('connector_connections.id', ondelete='CASCADE'), nullable=False),
        sa.Column('connector_type', sa.String(50), nullable=False),
        sa.Column('capability', sa.String(100), nullable=False),
        sa.Column('action', sa.String(50), nullable=False),
        sa.Column('status', sa.String(30), nullable=False),
        sa.Column('latency_ms', sa.Float(), nullable=True),
        sa.Column('provider_request_id', sa.String(100), nullable=True),
        sa.Column('sanitized_details', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_connector_audit_org_id', 'connector_audit_events', ['organization_id'])
    op.create_index('ix_connector_audit_conn_id', 'connector_audit_events', ['connector_connection_id'])
    op.create_index('ix_connector_audit_type', 'connector_audit_events', ['connector_type'])
    op.create_index('ix_connector_audit_capability', 'connector_audit_events', ['capability'])

    # 4. oauth_states table
    op.create_table(
        'oauth_states',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('connector_type', sa.String(50), nullable=False),
        sa.Column('state_token', sa.String(128), unique=True, nullable=False),
        sa.Column('redirect_uri', sa.String(500), nullable=False),
        sa.Column('scopes', sa.JSON(), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('used_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_oauth_states_org_id', 'oauth_states', ['organization_id'])
    op.create_index('ix_oauth_states_state_token', 'oauth_states', ['state_token'])


def downgrade() -> None:
    op.drop_table('oauth_states')
    op.drop_table('connector_audit_events')
    op.drop_table('employee_connector_permissions')
    op.drop_table('connector_connections')
