"""Unit and integration tests for deterministic bottleneck detection and insight generation."""

import uuid
import pytest
from app.analytics.insights import InsightGenerator
from app.models.insight import Insight
from app.models.organization import Organization


def test_insight_rule_evaluations():
    # 1. Rate limiting trigger
    findings = InsightGenerator.evaluate_rules(
        org_id="test_org",
        task_data={"total": 10, "completed": 8, "failed": 2},
        step_data={"total_steps": 20, "retried_steps": 1, "failing_steps": {}},
        approval_data={"pending_approvals": 0, "pending_reviews": 0},
        tool_data={"total": 15},
        connector_data={
            "total": 20,
            "by_type": {
                "slack": {"total": 15, "rate_limit": 4, "auth_failure": 0},
                "google_drive": {"total": 5, "rate_limit": 0, "auth_failure": 1},
            },
        },
        safety_data={"secret_leaks": 1, "prompt_injections": 4},
        reliability_score=0.92,
        automation_rate=0.85,
    )

    types = [f["type"] for f in findings]
    titles = [f["title"] for f in findings]

    assert "CONNECTOR" in types
    assert "SECURITY" in types
    assert any("Slack" in t for t in titles)
    assert any("Google Drive" in t for t in titles)
    assert any("Sensitive Credential Leakage" in t for t in titles)
    assert any("Adversarial Prompt Injections" in t for t in titles)


def test_insight_sync_and_status_mutation(db_session, auth_org):
    # Sync generated findings
    findings = [
        {
            "type": "WORKFLOW",
            "severity": "HIGH",
            "title": "Workflow Bottleneck: Step 'data_fetch'",
            "description": "Step failed repeatedly.",
            "evidence": {"failed": 3, "total": 4},
            "affected_entity_type": "workflow_step",
            "affected_entity_id": "data_fetch",
        }
    ]

    synced = InsightGenerator.sync_insights_to_db(db_session, auth_org.id, findings)
    assert len(synced) == 1
    insight_id = synced[0].id
    assert synced[0].status == "ACTIVE"

    # List
    listed = InsightGenerator.list_insights(db_session, auth_org.id)
    assert len(listed) >= 1
    assert listed[0].id == insight_id

    # Update status to ACKNOWLEDGED
    updated = InsightGenerator.update_insight_status(db_session, auth_org.id, insight_id, "ACKNOWLEDGED")
    assert updated.status == "ACKNOWLEDGED"

    # Update status to DISMISSED
    updated2 = InsightGenerator.update_insight_status(db_session, auth_org.id, insight_id, "DISMISSED")
    assert updated2.status == "DISMISSED"

