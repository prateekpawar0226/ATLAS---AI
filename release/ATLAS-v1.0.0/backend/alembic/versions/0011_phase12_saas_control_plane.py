"""Phase 12 migration: SaaS Control Plane, Plans, Quotas & Usage Governance

Revision ID: 0011_phase12_saas_control_plane
Revises: 0010_phase11_analytics
Create Date: 2026-08-18 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0011_phase12_saas_control_plane'
down_revision: Union[str, None] = '0010_phase11_analytics'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. plans table
    op.create_table(
        'plans',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('code', sa.String(50), nullable=False, unique=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='ACTIVE'),
        sa.Column('version', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_plans_code', 'plans', ['code'], unique=True)
    op.create_index('ix_plans_status', 'plans', ['status'])

    # 2. plan_versions table
    op.create_table(
        'plan_versions',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('plan_id', sa.String(36), sa.ForeignKey('plans.id', ondelete='CASCADE'), nullable=False),
        sa.Column('version', sa.Integer(), nullable=False),
        sa.Column('entitlements', sa.JSON(), nullable=False),
        sa.Column('quotas', sa.JSON(), nullable=False),
        sa.Column('effective_from', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('plan_id', 'version', name='uq_plan_version'),
    )
    op.create_index('ix_plan_versions_plan_id', 'plan_versions', ['plan_id'])
    op.create_index('ix_plan_versions_version', 'plan_versions', ['version'])

    # 3. organization_plan_assignments table
    op.create_table(
        'organization_plan_assignments',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('plan_id', sa.String(36), sa.ForeignKey('plans.id', ondelete='RESTRICT'), nullable=False),
        sa.Column('plan_version_id', sa.String(36), sa.ForeignKey('plan_versions.id', ondelete='RESTRICT'), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='ACTIVE'),
        sa.Column('trial_starts_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('trial_ends_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('grace_ends_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('custom_quota_overrides', sa.JSON(), nullable=True),
        sa.Column('custom_entitlement_overrides', sa.JSON(), nullable=True),
        sa.Column('assigned_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_org_plan_assignments_org_id', 'organization_plan_assignments', ['organization_id'], unique=True)
    op.create_index('ix_org_plan_assignments_plan_id', 'organization_plan_assignments', ['plan_id'])
    op.create_index('ix_org_plan_assignments_status', 'organization_plan_assignments', ['status'])

    # 4. usage_records table
    op.create_table(
        'usage_records',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('metric', sa.String(50), nullable=False),
        sa.Column('quantity', sa.Float(), nullable=False, server_default='1.0'),
        sa.Column('source', sa.String(50), nullable=False),
        sa.Column('reference_id', sa.String(100), nullable=True),
        sa.Column('usage_event_key', sa.String(100), nullable=True),
        sa.Column('period_bucket', sa.String(20), nullable=False),
        sa.Column('occurred_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.UniqueConstraint('organization_id', 'usage_event_key', name='uq_org_usage_event_key'),
    )
    op.create_index('ix_usage_records_org_id', 'usage_records', ['organization_id'])
    op.create_index('ix_usage_records_metric', 'usage_records', ['metric'])
    op.create_index('ix_usage_records_period_bucket', 'usage_records', ['period_bucket'])
    op.create_index('ix_usage_records_occurred_at', 'usage_records', ['occurred_at'])
    op.create_index('ix_usage_records_org_metric_period', 'usage_records', ['organization_id', 'metric', 'period_bucket'])

    # 5. quota_reservations table
    op.create_table(
        'quota_reservations',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('metric', sa.String(50), nullable=False),
        sa.Column('quantity', sa.Float(), nullable=False, server_default='1.0'),
        sa.Column('reservation_key', sa.String(100), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='RESERVED'),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_quota_reservations_org_id', 'quota_reservations', ['organization_id'])
    op.create_index('ix_quota_reservations_metric', 'quota_reservations', ['metric'])
    op.create_index('ix_quota_reservations_key', 'quota_reservations', ['reservation_key'])
    op.create_index('ix_quota_reservations_status', 'quota_reservations', ['status'])
    op.create_index('ix_quota_reservations_expires_at', 'quota_reservations', ['expires_at'])
    op.create_index('ix_quota_reservations_org_status', 'quota_reservations', ['organization_id', 'status'])

    # 6. saas_audit_events table
    op.create_table(
        'saas_audit_events',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('event_type', sa.String(50), nullable=False),
        sa.Column('action', sa.String(50), nullable=False),
        sa.Column('details', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_saas_audit_events_org_id', 'saas_audit_events', ['organization_id'])
    op.create_index('ix_saas_audit_events_event_type', 'saas_audit_events', ['event_type'])
    op.create_index('ix_saas_audit_events_created_at', 'saas_audit_events', ['created_at'])


def downgrade() -> None:
    op.drop_table('saas_audit_events')
    op.drop_table('quota_reservations')
    op.drop_table('usage_records')
    op.drop_table('organization_plan_assignments')
    op.drop_table('plan_versions')
    op.drop_table('plans')
