"""Phase 8 migration: guardrail_events and review_requests

Revision ID: 0007_phase8_guardrails_and_reviews
Revises: 0006_phase7_task_workflow
Create Date: 2026-08-17 22:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0007_phase8_guardrails_and_reviews'
down_revision: Union[str, None] = '0006_phase7_task_workflow'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. guardrail_events table
    op.create_table(
        'guardrail_events',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('event_type', sa.String(50), nullable=False),
        sa.Column('decision', sa.String(20), nullable=False, server_default='ALLOW'),
        sa.Column('category', sa.String(50), nullable=False),
        sa.Column('rule_id', sa.String(100), nullable=True),
        sa.Column('confidence', sa.Float(), nullable=False, server_default='1.0'),
        sa.Column('reason_safe', sa.Text(), nullable=True),
        sa.Column('employee_id', sa.String(36), sa.ForeignKey('employees.id'), nullable=False),
        sa.Column('conversation_id', sa.String(36), nullable=True),
        sa.Column('task_id', sa.String(36), nullable=True),
        sa.Column('sanitized_payload', sa.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_guardrail_events_event_type', 'guardrail_events', ['event_type'])
    op.create_index('ix_guardrail_events_decision', 'guardrail_events', ['decision'])
    op.create_index('ix_guardrail_events_category', 'guardrail_events', ['category'])
    op.create_index('ix_guardrail_events_employee_id', 'guardrail_events', ['employee_id'])
    op.create_index('ix_guardrail_events_conversation_id', 'guardrail_events', ['conversation_id'])
    op.create_index('ix_guardrail_events_task_id', 'guardrail_events', ['task_id'])

    # 2. review_requests table
    op.create_table(
        'review_requests',
        sa.Column('id', sa.String(36), primary_key=True),
        sa.Column('employee_id', sa.String(36), sa.ForeignKey('employees.id'), nullable=False),
        sa.Column('conversation_id', sa.String(36), nullable=True),
        sa.Column('task_id', sa.String(36), nullable=True),
        sa.Column('step_id', sa.String(36), nullable=True),
        sa.Column('category', sa.String(50), nullable=False),
        sa.Column('severity', sa.String(20), nullable=False, server_default='MEDIUM'),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('safe_context', sa.JSON(), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default='PENDING'),
        sa.Column('decision_reason', sa.Text(), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('resolved_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('resolved_by', sa.String(100), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_review_requests_employee_id', 'review_requests', ['employee_id'])
    op.create_index('ix_review_requests_conversation_id', 'review_requests', ['conversation_id'])
    op.create_index('ix_review_requests_task_id', 'review_requests', ['task_id'])
    op.create_index('ix_review_requests_status', 'review_requests', ['status'])


def downgrade() -> None:
    op.drop_table('review_requests')
    op.drop_table('guardrail_events')
