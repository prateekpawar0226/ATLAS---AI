"""Phase 9 migration: multi-tenancy, organizations, users, memberships, auth, and tenant scoping

Revision ID: 0008_phase9_multitenancy_and_auth
Revises: 0007_phase8_guardrails_and_reviews
Create Date: 2026-08-17 23:00:00.000000

"""
from typing import Sequence, Union
import uuid
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0008_phase9_multitenancy_and_auth'
down_revision: Union[str, None] = '0007_phase8_guardrails_and_reviews'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. users table
    op.create_table(
        'users',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('display_name', sa.String(100), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='ACTIVE'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('last_login_at', sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_status', 'users', ['status'])

    # 2. organizations table
    op.create_table(
        'organizations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('slug', sa.String(100), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='ACTIVE'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_organizations_slug', 'organizations', ['slug'], unique=True)
    op.create_index('ix_organizations_status', 'organizations', ['status'])

    # 3. memberships table
    op.create_table(
        'memberships',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('role', sa.String(20), nullable=False, server_default='MEMBER'),
        sa.Column('status', sa.String(20), nullable=False, server_default='ACTIVE'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('organization_id', 'user_id', name='uq_org_user_membership'),
    )
    op.create_index('ix_memberships_organization_id', 'memberships', ['organization_id'])
    op.create_index('ix_memberships_user_id', 'memberships', ['user_id'])
    op.create_index('ix_memberships_status', 'memberships', ['status'])

    # 4. refresh_tokens table
    op.create_table(
        'refresh_tokens',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('token_hash', sa.String(64), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_refresh_tokens_user_id', 'refresh_tokens', ['user_id'])
    op.create_index('ix_refresh_tokens_token_hash', 'refresh_tokens', ['token_hash'], unique=True)

    # 5. auth_audit_events table
    op.create_table(
        'auth_audit_events',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), nullable=True),
        sa.Column('organization_id', sa.String(36), nullable=True),
        sa.Column('event_type', sa.String(50), nullable=False),
        sa.Column('ip_address', sa.String(50), nullable=True),
        sa.Column('user_agent', sa.String(255), nullable=True),
        sa.Column('details', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_auth_audit_events_user_id', 'auth_audit_events', ['user_id'])
    op.create_index('ix_auth_audit_events_organization_id', 'auth_audit_events', ['organization_id'])
    op.create_index('ix_auth_audit_events_event_type', 'auth_audit_events', ['event_type'])

    # 6. Add organization_id and user tracking to existing tables
    op.add_column('employees', sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.add_column('employees', sa.Column('created_by_user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_employees_organization_id', 'employees', ['organization_id'])

    op.add_column('conversations', sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.add_column('conversations', sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_conversations_organization_id', 'conversations', ['organization_id'])
    op.create_index('ix_conversations_user_id', 'conversations', ['user_id'])

    op.add_column('documents', sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_documents_organization_id', 'documents', ['organization_id'])

    op.add_column('memories', sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_memories_organization_id', 'memories', ['organization_id'])

    op.add_column('tasks', sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.add_column('tasks', sa.Column('created_by_user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_tasks_organization_id', 'tasks', ['organization_id'])

    op.add_column('guardrail_events', sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_guardrail_events_organization_id', 'guardrail_events', ['organization_id'])

    op.add_column('review_requests', sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_review_requests_organization_id', 'review_requests', ['organization_id'])

    op.add_column('ai_interactions', sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_ai_interactions_organization_id', 'ai_interactions', ['organization_id'])

    op.add_column('evaluation_runs', sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True))
    op.create_index('ix_evaluation_runs_organization_id', 'evaluation_runs', ['organization_id'])


def downgrade() -> None:
    op.drop_index('ix_evaluation_runs_organization_id', table_name='evaluation_runs')
    op.drop_column('evaluation_runs', 'organization_id')

    op.drop_index('ix_ai_interactions_organization_id', table_name='ai_interactions')
    op.drop_column('ai_interactions', 'organization_id')

    op.drop_index('ix_review_requests_organization_id', table_name='review_requests')
    op.drop_column('review_requests', 'organization_id')

    op.drop_index('ix_guardrail_events_organization_id', table_name='guardrail_events')
    op.drop_column('guardrail_events', 'organization_id')

    op.drop_index('ix_tasks_organization_id', table_name='tasks')
    op.drop_column('tasks', 'created_by_user_id')
    op.drop_column('tasks', 'organization_id')

    op.drop_index('ix_memories_organization_id', table_name='memories')
    op.drop_column('memories', 'organization_id')

    op.drop_index('ix_documents_organization_id', table_name='documents')
    op.drop_column('documents', 'organization_id')

    op.drop_index('ix_conversations_user_id', table_name='conversations')
    op.drop_index('ix_conversations_organization_id', table_name='conversations')
    op.drop_column('conversations', 'user_id')
    op.drop_column('conversations', 'organization_id')

    op.drop_index('ix_employees_organization_id', table_name='employees')
    op.drop_column('employees', 'created_by_user_id')
    op.drop_column('employees', 'organization_id')

    op.drop_table('auth_audit_events')
    op.drop_table('refresh_tokens')
    op.drop_table('memberships')
    op.drop_table('organizations')
    op.drop_table('users')
