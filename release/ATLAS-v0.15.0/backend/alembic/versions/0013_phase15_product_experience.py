"""Phase 15 migration: Onboarding, Feedback, Feature Flags, Notifications, and User Preferences

Revision ID: 0013_phase15_product_experience
Revises: 0012_phase14_security_compliance
Create Date: 2026-08-18 00:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0013_phase15_product_experience'
down_revision: Union[str, None] = '0012_phase14_security_compliance'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. onboarding_progress table
    op.create_table(
        'onboarding_progress',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('current_step', sa.Integer(), nullable=False, default=1),
        sa.Column('completed_steps', sa.JSON(), nullable=False),
        sa.Column('selected_use_case', sa.String(60), nullable=True),
        sa.Column('is_completed', sa.Boolean(), nullable=False, default=False),
        sa.Column('progress_data', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index('ix_onboarding_progress_user_id', 'onboarding_progress', ['user_id'])
    op.create_index('ix_onboarding_progress_org_id', 'onboarding_progress', ['organization_id'])

    # 2. product_milestones table
    op.create_table(
        'product_milestones',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('milestone_key', sa.String(60), nullable=False),
        sa.Column('achieved_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('metadata_json', sa.JSON(), nullable=True),
    )
    op.create_index('ix_product_milestones_org_id', 'product_milestones', ['organization_id'])
    op.create_index('ix_product_milestones_key', 'product_milestones', ['milestone_key'])

    # 3. support_tickets table
    op.create_table(
        'support_tickets',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('category', sa.String(50), nullable=False, default='GENERAL'),
        sa.Column('subject', sa.String(200), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('priority', sa.String(20), nullable=False, default='MEDIUM'),
        sa.Column('status', sa.String(20), nullable=False, default='OPEN'),
        sa.Column('resolution_notes', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_support_tickets_org_id', 'support_tickets', ['organization_id'])
    op.create_index('ix_support_tickets_status', 'support_tickets', ['status'])

    # 4. product_feedback table
    op.create_table(
        'product_feedback',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=False),
        sa.Column('category', sa.String(30), nullable=False, default='USABILITY'),
        sa.Column('rating', sa.Integer(), nullable=True),
        sa.Column('comment', sa.Text(), nullable=False),
        sa.Column('page_url', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_product_feedback_org_id', 'product_feedback', ['organization_id'])

    # 5. feature_flags table
    op.create_table(
        'feature_flags',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('key', sa.String(100), unique=True, nullable=False),
        sa.Column('name', sa.String(150), nullable=False),
        sa.Column('description', sa.String(255), nullable=True),
        sa.Column('is_enabled', sa.Boolean(), nullable=False, default=False),
        sa.Column('is_global', sa.Boolean(), nullable=False, default=True),
        sa.Column('target_org_ids', sa.JSON(), nullable=False),
        sa.Column('rollout_percentage', sa.Integer(), nullable=False, default=100),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_feature_flags_key', 'feature_flags', ['key'])

    # 6. user_notifications table
    op.create_table(
        'user_notifications',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('organization_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='CASCADE'), nullable=False),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), nullable=True),
        sa.Column('notification_type', sa.String(50), nullable=False),
        sa.Column('title', sa.String(150), nullable=False),
        sa.Column('message', sa.String(255), nullable=False),
        sa.Column('link', sa.String(255), nullable=True),
        sa.Column('is_read', sa.Boolean(), nullable=False, default=False),
        sa.Column('metadata_json', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_user_notifications_org_id', 'user_notifications', ['organization_id'])
    op.create_index('ix_user_notifications_is_read', 'user_notifications', ['is_read'])

    # 7. user_preferences table
    op.create_table(
        'user_preferences',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('user_id', sa.String(36), sa.ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False),
        sa.Column('theme', sa.String(20), nullable=False, default='dark'),
        sa.Column('reduced_motion', sa.Boolean(), nullable=False, default=False),
        sa.Column('timezone', sa.String(50), nullable=False, default='UTC'),
        sa.Column('notifications_enabled', sa.Boolean(), nullable=False, default=True),
        sa.Column('default_org_id', sa.String(36), sa.ForeignKey('organizations.id', ondelete='SET NULL'), nullable=True),
        sa.Column('default_employee_id', sa.String(36), sa.ForeignKey('employees.id', ondelete='SET NULL'), nullable=True),
        sa.Column('tour_completed', sa.Boolean(), nullable=False, default=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_user_preferences_user_id', 'user_preferences', ['user_id'])


def downgrade() -> None:
    op.drop_table('user_preferences')
    op.drop_table('user_notifications')
    op.drop_table('feature_flags')
    op.drop_table('product_feedback')
    op.drop_table('support_tickets')
    op.drop_table('product_milestones')
    op.drop_table('onboarding_progress')
