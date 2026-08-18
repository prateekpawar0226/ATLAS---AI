"""Phase 11 migration: organizational intelligence, insights, and analytics snapshots

Revision ID: 0010_phase11_analytics
Revises: 0009_phase10_connectors
Create Date: 2026-08-18 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0010_phase11_analytics'
down_revision: Union[str, None] = '0009_phase10_connectors'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. insights table
    op.create_table(
        'insights',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('type', sa.String(50), nullable=False),
        sa.Column('severity', sa.String(20), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('evidence', sa.JSON(), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default='ACTIVE'),
        sa.Column('affected_entity_type', sa.String(50), nullable=True),
        sa.Column('affected_entity_id', sa.String(100), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_insights_organization_id', 'insights', ['organization_id'])
    op.create_index('ix_insights_type', 'insights', ['type'])
    op.create_index('ix_insights_severity', 'insights', ['severity'])
    op.create_index('ix_insights_status', 'insights', ['status'])
    op.create_index('ix_insights_created_at', 'insights', ['created_at'])
    op.create_index('ix_insights_org_status', 'insights', ['organization_id', 'status'])
    op.create_index('ix_insights_org_created', 'insights', ['organization_id', 'created_at'])

    # 2. analytics_daily_snapshots table
    op.create_table(
        'analytics_daily_snapshots',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('snapshot_date', sa.String(10), nullable=False),
        sa.Column('metric_category', sa.String(50), nullable=False),
        sa.Column('metrics', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_analytics_snapshots_organization_id', 'analytics_daily_snapshots', ['organization_id'])
    op.create_index('ix_analytics_snapshots_snapshot_date', 'analytics_daily_snapshots', ['snapshot_date'])
    op.create_index('ix_analytics_snapshots_metric_category', 'analytics_daily_snapshots', ['metric_category'])
    op.create_index('ix_analytics_snapshots_org_date', 'analytics_daily_snapshots', ['organization_id', 'snapshot_date'])


def downgrade() -> None:
    op.drop_table('analytics_daily_snapshots')
    op.drop_table('insights')
