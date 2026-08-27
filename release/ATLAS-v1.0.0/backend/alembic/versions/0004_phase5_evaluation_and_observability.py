"""Phase 5 migration: evaluation_cases, evaluation_runs, evaluation_case_results, ai_interactions

Revision ID: 0004_phase5_evaluation_and_observability
Revises: 0003_phase4_tool_executions
Create Date: 2026-08-17 19:37:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = '0004_phase5_evaluation_and_observability'
down_revision: Union[str, None] = '0003_phase4_tool_executions'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. evaluation_cases table
    op.create_table(
        'evaluation_cases',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('employee_id', sa.String(length=36), nullable=True),
        sa.Column('category', sa.String(length=50), nullable=False),
        sa.Column('difficulty', sa.String(length=20), server_default='medium', nullable=False),
        sa.Column('question', sa.Text(), nullable=False),
        sa.Column('expected_answer_facts', sa.JSON(), nullable=False),
        sa.Column('expected_sources', sa.JSON(), nullable=False),
        sa.Column('expected_tools', sa.JSON(), nullable=False),
        sa.Column('active', sa.Boolean(), server_default='true', nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_evaluation_cases_employee_id'), 'evaluation_cases', ['employee_id'], unique=False)
    op.create_index(op.f('ix_evaluation_cases_category'), 'evaluation_cases', ['category'], unique=False)
    op.create_index(op.f('ix_evaluation_cases_active'), 'evaluation_cases', ['active'], unique=False)

    # 2. evaluation_runs table
    op.create_table(
        'evaluation_runs',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('dataset_name', sa.String(length=100), server_default='synthetic_v1', nullable=False),
        sa.Column('total_cases', sa.Integer(), server_default='0', nullable=False),
        sa.Column('passed_cases', sa.Integer(), server_default='0', nullable=False),
        sa.Column('failed_cases', sa.Integer(), server_default='0', nullable=False),
        sa.Column('status', sa.String(length=20), server_default='running', nullable=False),
        sa.Column('metrics', sa.JSON(), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_evaluation_runs_dataset_name'), 'evaluation_runs', ['dataset_name'], unique=False)
    op.create_index(op.f('ix_evaluation_runs_status'), 'evaluation_runs', ['status'], unique=False)

    # 3. evaluation_case_results table
    op.create_table(
        'evaluation_case_results',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('run_id', sa.String(length=36), nullable=False),
        sa.Column('case_id', sa.String(length=36), nullable=True),
        sa.Column('question', sa.Text(), nullable=False),
        sa.Column('actual_answer', sa.Text(), server_default='', nullable=False),
        sa.Column('expected_facts', sa.JSON(), nullable=False),
        sa.Column('retrieved_sources', sa.JSON(), nullable=False),
        sa.Column('actual_tools', sa.JSON(), nullable=False),
        sa.Column('metrics', sa.JSON(), nullable=False),
        sa.Column('passed', sa.Boolean(), server_default='false', nullable=False),
        sa.Column('latency_ms', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['run_id'], ['evaluation_runs.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['case_id'], ['evaluation_cases.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_evaluation_case_results_run_id'), 'evaluation_case_results', ['run_id'], unique=False)
    op.create_index(op.f('ix_evaluation_case_results_case_id'), 'evaluation_case_results', ['case_id'], unique=False)
    op.create_index(op.f('ix_evaluation_case_results_passed'), 'evaluation_case_results', ['passed'], unique=False)

    # 4. ai_interactions table
    op.create_table(
        'ai_interactions',
        sa.Column('id', sa.String(length=36), nullable=False),
        sa.Column('request_id', sa.String(length=64), nullable=False),
        sa.Column('employee_id', sa.String(length=36), nullable=False),
        sa.Column('conversation_id', sa.String(length=36), nullable=False),
        sa.Column('total_latency_ms', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('retrieval_latency_ms', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('model_latency_ms', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('tool_latency_ms', sa.Float(), server_default='0.0', nullable=False),
        sa.Column('tool_call_count', sa.Integer(), server_default='0', nullable=False),
        sa.Column('retrieval_count', sa.Integer(), server_default='0', nullable=False),
        sa.Column('stages', sa.JSON(), nullable=False),
        sa.Column('status', sa.String(length=20), server_default='success', nullable=False),
        sa.Column('error_category', sa.String(length=50), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(['employee_id'], ['employees.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['conversation_id'], ['conversations.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index(op.f('ix_ai_interactions_request_id'), 'ai_interactions', ['request_id'], unique=False)
    op.create_index(op.f('ix_ai_interactions_employee_id'), 'ai_interactions', ['employee_id'], unique=False)
    op.create_index(op.f('ix_ai_interactions_conversation_id'), 'ai_interactions', ['conversation_id'], unique=False)
    op.create_index(op.f('ix_ai_interactions_status'), 'ai_interactions', ['status'], unique=False)
    op.create_index(op.f('ix_ai_interactions_created_at'), 'ai_interactions', ['created_at'], unique=False)


def downgrade() -> None:
    op.drop_table('ai_interactions')
    op.drop_table('evaluation_case_results')
    op.drop_table('evaluation_runs')
    op.drop_table('evaluation_cases')
