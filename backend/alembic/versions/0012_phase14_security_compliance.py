"""Phase 14 migration: Security Controls, Incidents, Reviews, Risk Acceptance, and Privacy Settings

Revision ID: 0012_phase14_security_compliance
Revises: 0011_phase12_saas_control_plane
Create Date: 2026-08-18 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0012_phase14_security_compliance'
down_revision: Union[str, None] = '0011_phase12_saas_control_plane'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. security_controls table
    op.create_table(
        'security_controls',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('control_id', sa.String(64), nullable=False, unique=True),
        sa.Column('category', sa.String(64), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=False),
        sa.Column('implementation_status', sa.String(32), nullable=False, server_default='IMPLEMENTED'),
        sa.Column('evidence_reference', sa.String(255), nullable=True),
        sa.Column('last_verified_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('owner_role', sa.String(32), nullable=False, server_default='ADMIN'),
        sa.Column('severity_if_missing', sa.String(32), nullable=False, server_default='HIGH'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_security_controls_control_id', 'security_controls', ['control_id'], unique=True)
    op.create_index('ix_security_controls_category', 'security_controls', ['category'])
    op.create_index('ix_security_controls_status', 'security_controls', ['implementation_status'])

    # 2. security_incidents table
    op.create_table(
        'security_incidents',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True),
        sa.Column('category', sa.String(64), nullable=False),
        sa.Column('severity', sa.String(32), nullable=False, server_default='MEDIUM'),
        sa.Column('status', sa.String(32), nullable=False, server_default='DETECTED'),
        sa.Column('summary', sa.String(500), nullable=False),
        sa.Column('details', sa.JSON(), nullable=True),
        sa.Column('evidence_reference', sa.String(255), nullable=True),
        sa.Column('detected_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_security_incidents_org_id', 'security_incidents', ['organization_id'])
    op.create_index('ix_security_incidents_category', 'security_incidents', ['category'])
    op.create_index('ix_security_incidents_status', 'security_incidents', ['status'])

    # 3. security_reviews table
    op.create_table(
        'security_reviews',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True),
        sa.Column('control_id', sa.String(64), nullable=True),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('severity', sa.String(32), nullable=False, server_default='MEDIUM'),
        sa.Column('status', sa.String(32), nullable=False, server_default='OPEN'),
        sa.Column('affected_component', sa.String(128), nullable=False),
        sa.Column('mitigation_plan', sa.Text(), nullable=True),
        sa.Column('evidence', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_security_reviews_org_id', 'security_reviews', ['organization_id'])
    op.create_index('ix_security_reviews_status', 'security_reviews', ['status'])

    # 4. risk_acceptances table
    op.create_table(
        'risk_acceptances',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=True),
        sa.Column('review_id', sa.String(36), sa.ForeignKey('security_reviews.id', ondelete='CASCADE'), nullable=False),
        sa.Column('risk_description', sa.Text(), nullable=False),
        sa.Column('justification', sa.Text(), nullable=False),
        sa.Column('owner_role', sa.String(32), nullable=False, server_default='OWNER'),
        sa.Column('status', sa.String(32), nullable=False, server_default='ACTIVE'),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_risk_acceptances_org_id', 'risk_acceptances', ['organization_id'])
    op.create_index('ix_risk_acceptances_review_id', 'risk_acceptances', ['review_id'])

    # 5. privacy_settings table
    op.create_table(
        'privacy_settings',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False, unique=True),
        sa.Column('conversation_retention_days', sa.Integer(), nullable=False, server_default='365'),
        sa.Column('memory_retention_days', sa.Integer(), nullable=False, server_default='730'),
        sa.Column('audit_retention_days', sa.Integer(), nullable=False, server_default='1095'),
        sa.Column('analytics_participation', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('data_processing_status', sa.String(32), nullable=False, server_default='ACTIVE'),
        sa.Column('connector_data_handling', sa.String(32), nullable=False, server_default='DATA_MINIMIZED'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_privacy_settings_org_id', 'privacy_settings', ['organization_id'], unique=True)

    # 6. data_exports table
    op.create_table(
        'data_exports',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('requested_by_user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('status', sa.String(32), nullable=False, server_default='PENDING'),
        sa.Column('export_type', sa.String(32), nullable=False, server_default='FULL_PORTABILITY'),
        sa.Column('archive_filename', sa.String(255), nullable=True),
        sa.Column('size_bytes', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('sha256', sa.String(64), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_data_exports_org_id', 'data_exports', ['organization_id'])

    # 7. data_deletion_requests table
    op.create_table(
        'data_deletion_requests',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('requested_by_user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='SET NULL'), nullable=True),
        sa.Column('scope', sa.String(32), nullable=False, server_default='ORGANIZATION'),
        sa.Column('status', sa.String(32), nullable=False, server_default='REQUESTED'),
        sa.Column('scheduled_for', sa.DateTime(timezone=True), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_data_deletion_requests_org_id', 'data_deletion_requests', ['organization_id'])


def downgrade() -> None:
    op.drop_table('data_deletion_requests')
    op.drop_table('data_exports')
    op.drop_table('privacy_settings')
    op.drop_table('risk_acceptances')
    op.drop_table('security_reviews')
    op.drop_table('security_incidents')
    op.drop_table('security_controls')
