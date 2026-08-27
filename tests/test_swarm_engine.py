"""Tests for Multi-Agent Swarm Collaboration & Task Hand-Off Engine."""

import pytest
from app.workflow.swarm import SwarmDelegationEngine, SwarmStatus


def test_swarm_delegation_engine_basic():
    """Verify swarm delegation with domain specialists."""
    engine = SwarmDelegationEngine()
    execution = engine.delegate_swarm_task(
        organization_id="org-test-1",
        goal="Audit Q3 vendor security, MSA legal liability caps, and foreign exchange currency exposure",
        initiating_employee="Sophia Vance",
    )

    assert execution.id.startswith("swarm-")
    assert execution.organization_id == "org-test-1"
    assert execution.status == SwarmStatus.COMPLETED
    assert len(execution.sub_tasks) >= 3
    assert execution.final_synthesis is not None
    assert "Sophia Vance" in execution.final_synthesis


def test_swarm_listing_and_retrieval():
    """Verify execution tracking and retrieval."""
    engine = SwarmDelegationEngine()
    ex1 = engine.delegate_swarm_task("org-100", "Review enterprise kubernetes cloud architecture")
    ex2 = engine.delegate_swarm_task("org-200", "Review SOC 2 compliance policy")

    all_execs = engine.list_executions()
    assert len(all_execs) >= 2

    org100_execs = engine.list_executions("org-100")
    assert len(org100_execs) == 1
    assert org100_execs[0].id == ex1.id

    fetched = engine.get_execution(ex2.id)
    assert fetched is not None
    assert fetched.id == ex2.id
