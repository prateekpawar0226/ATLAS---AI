"""Deterministic bottleneck detection and organizational insight generation engine."""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.models.insight import Insight
from app.analytics.exceptions import InsightNotFoundError


class InsightGenerator:
    """Evaluates deterministic rules over aggregated operational data to synthesize actionable organizational insights."""

    @staticmethod
    def evaluate_rules(
        org_id: str,
        task_data: Dict[str, Any],
        step_data: Dict[str, Any],
        approval_data: Dict[str, Any],
        tool_data: Dict[str, Any],
        connector_data: Dict[str, Any],
        safety_data: Dict[str, Any],
        reliability_score: float,
        automation_rate: float,
    ) -> List[Dict[str, Any]]:
        """Generates deterministic findings based on explicit thresholds and operational evidence."""
        findings: List[Dict[str, Any]] = []

        # 1. Connector Rate-Limiting Bottleneck
        for conn_type, stats in connector_data.get("by_type", {}).items():
            rate_limits = stats.get("rate_limit", 0)
            if rate_limits >= 3:
                severity = "CRITICAL" if rate_limits >= 10 else "HIGH"
                findings.append({
                    "type": "CONNECTOR",
                    "severity": severity,
                    "title": f"Connector Rate-Limiting: {conn_type.replace('_', ' ').title()}",
                    "description": f"{conn_type.title()} connector encountered {rate_limits} HTTP 429 rate-limited responses during the selected period.",
                    "evidence": {
                        "connector_type": conn_type,
                        "rate_limit_events": rate_limits,
                        "total_operations": stats.get("total", 0),
                        "threshold": 3,
                    },
                    "affected_entity_type": "connector",
                    "affected_entity_id": conn_type,
                })

            auth_failures = stats.get("auth_failure", 0)
            if auth_failures >= 1:
                findings.append({
                    "type": "CONNECTOR",
                    "severity": "HIGH",
                    "title": f"Connector Authentication Failure: {conn_type.replace('_', ' ').title()}",
                    "description": f"{conn_type.title()} connector encountered {auth_failures} authentication/token authorization failures.",
                    "evidence": {
                        "connector_type": conn_type,
                        "auth_failures": auth_failures,
                        "threshold": 1,
                    },
                    "affected_entity_type": "connector",
                    "affected_entity_id": conn_type,
                })

        # 2. Frequently Failing Workflow Steps
        for step_name, s_info in step_data.get("failing_steps", {}).items():
            total_attempts = s_info.get("total", 0)
            failed_attempts = s_info.get("failed", 0)
            if total_attempts >= 3 and (failed_attempts / total_attempts) >= 0.25:
                fail_pct = round((failed_attempts / total_attempts) * 100, 1)
                findings.append({
                    "type": "WORKFLOW",
                    "severity": "HIGH",
                    "title": f"Workflow Bottleneck: Step '{step_name}'",
                    "description": f"Workflow step '{step_name}' experienced a high failure rate of {fail_pct}% ({failed_attempts}/{total_attempts} attempts).",
                    "evidence": {
                        "step_name": step_name,
                        "failed_attempts": failed_attempts,
                        "total_attempts": total_attempts,
                        "failure_rate": fail_pct,
                        "threshold": "25% with >= 3 attempts",
                    },
                    "affected_entity_type": "workflow_step",
                    "affected_entity_id": step_name,
                })

        # 3. Frequent Workflow Retries
        total_steps = step_data.get("total_steps", 0)
        retried_steps = step_data.get("retried_steps", 0)
        if total_steps >= 5 and (retried_steps / total_steps) >= 0.20:
            retry_pct = round((retried_steps / total_steps) * 100, 1)
            findings.append({
                "type": "WORKFLOW",
                "severity": "MEDIUM",
                "title": "High Step Retry Frequency",
                "description": f"{retry_pct}% of workflow steps required automatic retry recovery during execution.",
                "evidence": {
                    "retried_steps": retried_steps,
                    "total_steps": total_steps,
                    "retry_rate": retry_pct,
                    "threshold": "20%",
                },
                "affected_entity_type": "workflow",
                "affected_entity_id": None,
            })

        # 4. Human Approval Queue Backlog
        pending_approvals = approval_data.get("pending_approvals", 0)
        pending_reviews = approval_data.get("pending_reviews", 0)
        if pending_approvals >= 5 or pending_reviews >= 10:
            findings.append({
                "type": "APPROVAL",
                "severity": "HIGH",
                "title": "Human Approval Queue Bottleneck",
                "description": f"Operational backlog detected: {pending_approvals} pending task approvals and {pending_reviews} pending safety reviews require operator sign-off.",
                "evidence": {
                    "pending_approvals": pending_approvals,
                    "pending_reviews": pending_reviews,
                    "threshold": ">= 5 approvals or >= 10 reviews",
                },
                "affected_entity_type": "approval_queue",
                "affected_entity_id": None,
            })

        # 5. Security & Safety Incidents
        secret_leaks = safety_data.get("secret_leaks", 0)
        prompt_injections = safety_data.get("prompt_injections", 0)
        if secret_leaks >= 1:
            findings.append({
                "type": "SECURITY",
                "severity": "CRITICAL",
                "title": "Sensitive Credential Leakage Intercepted",
                "description": f"{secret_leaks} outbound responses contained sensitive credentials that were blocked or redacted by the guardrail engine.",
                "evidence": {
                    "secret_leak_detections": secret_leaks,
                    "action_taken": "AUTO_REDACT_AND_LOG",
                    "threshold": 1,
                },
                "affected_entity_type": "guardrails",
                "affected_entity_id": None,
            })
        if prompt_injections >= 3:
            findings.append({
                "type": "SECURITY",
                "severity": "HIGH",
                "title": "Adversarial Prompt Injections Blocked",
                "description": f"{prompt_injections} adversarial prompt injection attempts were intercepted and neutralized during the period.",
                "evidence": {
                    "injection_events": prompt_injections,
                    "threshold": 3,
                },
                "affected_entity_type": "guardrails",
                "affected_entity_id": None,
            })

        # 6. Low System Reliability
        total_ops = (
            task_data.get("total", 0)
            + tool_data.get("total", 0)
            + connector_data.get("total", 0)
        )
        if total_ops >= 5 and reliability_score < 0.80:
            findings.append({
                "type": "RELIABILITY",
                "severity": "HIGH",
                "title": "Sub-Optimal System Reliability Score",
                "description": f"ATLAS Operational Reliability Score is {reliability_score:.2f} (below the operational benchmark of 0.80).",
                "evidence": {
                    "reliability_score": reliability_score,
                    "total_operations": total_ops,
                    "benchmark": 0.80,
                },
                "affected_entity_type": "system",
                "affected_entity_id": None,
            })

        # 7. High Autonomous Task Execution Achievement
        completed_tasks = task_data.get("completed", 0)
        if completed_tasks >= 5 and automation_rate >= 0.90:
            auto_pct = round(automation_rate * 100, 1)
            findings.append({
                "type": "PERFORMANCE",
                "severity": "INFO",
                "title": "High Autonomous Execution Rate",
                "description": f"{auto_pct}% of tasks executed completely autonomously without requiring human intervention.",
                "evidence": {
                    "completed_tasks": completed_tasks,
                    "automation_rate": auto_pct,
                    "threshold": "90% with >= 5 tasks",
                },
                "affected_entity_type": "organization",
                "affected_entity_id": None,
            })

        return findings

    @staticmethod
    def sync_insights_to_db(
        db: Session,
        org_id: str,
        evaluated_findings: List[Dict[str, Any]],
    ) -> List[Insight]:
        """Synchronizes evaluated findings with persistent database records without duplicating active alerts."""
        active_db_insights = (
            db.query(Insight)
            .filter(Insight.organization_id == org_id, Insight.status == "ACTIVE")
            .all()
        )
        active_titles = {i.title: i for i in active_db_insights}
        created_or_existing: List[Insight] = []

        for finding in evaluated_findings:
            title = finding["title"]
            if title in active_titles:
                # Update existing active insight evidence
                existing = active_titles[title]
                existing.evidence = finding["evidence"]
                existing.updated_at = datetime.now(timezone.utc)
                created_or_existing.append(existing)
            else:
                # Create new insight
                new_insight = Insight(
                    id=str(uuid.uuid4()),
                    organization_id=org_id,
                    type=finding["type"],
                    severity=finding["severity"],
                    title=finding["title"],
                    description=finding["description"],
                    evidence=finding["evidence"],
                    status="ACTIVE",
                    affected_entity_type=finding.get("affected_entity_type"),
                    affected_entity_id=finding.get("affected_entity_id"),
                    created_at=datetime.now(timezone.utc),
                    updated_at=datetime.now(timezone.utc),
                )
                db.add(new_insight)
                created_or_existing.append(new_insight)

        db.commit()
        return created_or_existing

    @staticmethod
    def list_insights(
        db: Session,
        org_id: str,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        limit: int = 50,
    ) -> List[Insight]:
        """Lists insights for an organization with optional status and severity filtering."""
        query = db.query(Insight).filter(Insight.organization_id == org_id)
        if status:
            query = query.filter(Insight.status == status.upper())
        if severity:
            query = query.filter(Insight.severity == severity.upper())

        return query.order_by(Insight.created_at.desc()).limit(limit).all()

    @staticmethod
    def update_insight_status(
        db: Session,
        org_id: str,
        insight_id: str,
        new_status: str,
    ) -> Insight:
        """Updates insight status (ACTIVE, ACKNOWLEDGED, DISMISSED) with tenant scoping."""
        insight = (
            db.query(Insight)
            .filter(Insight.id == insight_id, Insight.organization_id == org_id)
            .first()
        )
        if not insight:
            raise InsightNotFoundError(f"Insight '{insight_id}' not found in organization.")

        status_norm = new_status.upper()
        if status_norm not in ["ACTIVE", "ACKNOWLEDGED", "DISMISSED"]:
            status_norm = "ACKNOWLEDGED"

        insight.status = status_norm
        insight.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(insight)
        return insight
