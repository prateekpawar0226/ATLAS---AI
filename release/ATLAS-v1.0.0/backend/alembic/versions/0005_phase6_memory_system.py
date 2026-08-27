"""Phase 6 migration: memories and memory_audit_logs

Revision ID: 0005_phase6_memory_system
Revises: 0004_phase5_evaluation_and_observability
Create Date: 2026-08-17 20:00:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0005_phase6_memory_system'
down_revision: Union[str, None] = '0004_phase5_evaluation_and_observability'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. memories table
    op.create_table(
        'memories',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('employee_id', sa.String(length=36), nullable=False),
        sa.Column('user_scope_id', sa.String(length=64), server_default='default_user', nullable=True),
        sa.Column('memory_type', sa.String(length=30), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('normalized_content', sa.Text(), nullable=False),
        sa.Column('source', sa.String(length=40), server_default='EXPLICIT_USER_REQUEST', nullable=False),
        sa.Column('source_conversation_id', sa.String(length=36), nullable=True),
        sa.Column('importance', sa.Float(), server_default='0.5', nullable=False),
        sa.Column('confidence', sa.Float(), server_default='1.0', nullable=False),
        sa.Column('status', sa.String(length=20), server_default='ACTIVE', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('last_accessed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['source_conversation_id'], ['conversations.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_memories_employee_id'), 'memories', ['employee_id'], unique=False)
    op.create_index(op.f('ix_memories_user_scope_id'), 'memories', ['user_scope_id'], unique=False)
    op.create_index(op.f('ix_memories_memory_type'), 'memories', ['memory_type'], unique=False)
    op.create_index(op.f('ix_memories_normalized_content'), 'memories', ['normalized_content'], unique=False)
    op.create_index(op.f('ix_memories_source_conversation_id'), 'memories', ['source_conversation_id'], unique=False)
    op.create_index(op.f('ix_memories_status'), 'memories', ['status'], unique=False)
    op.create_index(op.f('ix_memories_created_at'), 'memories', ['created_at'], unique=False)
    op.create_index(op.f('ix_memories_expires_at'), 'memories', ['expires_at'], unique=False)

    # 2. memory_audit_logs table
    op.create_table(
        'memory_audit_logs',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('memory_id', sa.String(length=36), nullable=False),
        sa.Column('employee_id', sa.String(length=36), nullable=False),
        sa.Column('action', sa.String(length=20), nullable=False),
        sa.Column('actor', sa.String(length=50), server_default='system', nullable=False),
        sa.Column('details', sa.JSON(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['memory_id'], ['memories.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_memory_audit_logs_memory_id'), 'memory_audit_logs', ['memory_id'], unique=False)
    op.create_index(op.f('ix_memory_audit_logs_employee_id'), 'memory_audit_logs', ['employee_id'], unique=False)
    op.create_index(op.f('ix_memory_audit_logs_action'), 'memory_audit_logs', ['action'], unique=False)
    op.create_index(op.f('ix_memory_audit_logs_created_at'), 'memory_audit_logs', ['created_at'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_memory_audit_logs_created_at'), table_name='memory_audit_logs')
    op.drop_index(op.f('ix_memory_audit_logs_action'), table_name='memory_audit_logs')
    op.drop_index(op.f('ix_memory_audit_logs_employee_id'), table_name='memory_audit_logs')
    op.drop_index(op.f('ix_memory_audit_logs_memory_id'), table_name='memory_audit_logs')
    op.drop_table('memory_audit_logs')

    op.drop_index(op.f('ix_memories_expires_at'), table_name='memories')
    op.drop_index(op.f('ix_memories_created_at'), table_name='memories')
    op.drop_index(op.f('ix_memories_status'), table_name='memories')
    op.drop_index(op.f('ix_memories_source_conversation_id'), table_name='memories')
    op.drop_index(op.f('ix_memories_normalized_content'), table_name='memories')
    op.drop_index(op.f('ix_memories_memory_type'), table_name='memories')
    op.drop_index(op.f('ix_memories_user_scope_id'), table_name='memories')
    op.drop_index(op.f('ix_memories_employee_id'), table_name='memories')
    op.drop_table('memories')
