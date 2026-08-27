"""Repository layer executing bounded, organization-scoped SQL aggregation queries for Analytics."""

from datetime import datetime
from typing import Any, Dict, List, Optional
from sqlalchemy import func, case, and_, desc
from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.task import Task, TaskStep, Approval
from app.models.guardrail import GuardrailEvent, ReviewRequest
from app.models.tool_execution import ToolExecution
from app.models.ai_interaction import AIInteraction
from app.models.connector import ConnectorConnection, ConnectorAuditEvent
from app.models.memory import Memory, MemoryAuditLog
from app.models.insight import Insight


class AnalyticsRepository:
    """Provides optimized, tenant-isolated data access for analytical calculations."""

    @staticmethod
    def get_employee_counts(db: Session, org_id: str) -> Dict[str, int]:
        """Returns total, active, and archived employee counts for the organization."""
        results = (
            db.query(
                func.count(Employee.id).label("total"),
                func.sum(case((Employee.status == "active", 1), else_=0)).label("active"),
                func.sum(case((Employee.status == "archived", 1), else_=0)).label("archived"),
            )
            .filter(Employee.organization_id == org_id)
            .first()
        )
        total = results.total or 0
        active = results.active or 0
        archived = results.archived or 0
        return {"total": total, "active": active, "archived": archived}

    @staticmethod
    def get_task_aggregates(
        db: Session,
        org_id: str,
        start_date: datetime,
        end_date: datetime,
        employee_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Calculates task volume, status breakdown, retry, and duration metrics."""
        query = db.query(Task).filter(
            Task.organization_id == org_id,
            Task.created_at >= start_date,
            Task.created_at <= end_date,
        )
        if employee_id:
            query = query.filter(Task.employee_id == employee_id)

        tasks = query.all()
        total_tasks = len(tasks)

        completed = 0
        failed = 0
        cancelled = 0
        running = 0
        pending = 0
        waiting_approval = 0
        requires_approval_count = 0
        retried_count = 0
        recovered_count = 0
        durations: List[float] = []

        for t in tasks:
            status = (t.status or "").upper()
            has_retries = any((s.retry_count or 0) > 0 for s in t.steps) if t.steps else False
            req_approval = bool(t.approvals) or (any(s.requires_approval for s in t.steps) if t.steps else False) or status == "WAITING_APPROVAL"

            if status == "COMPLETED":
                completed += 1
                if t.started_at and t.completed_at:
                    durations.append((t.completed_at - t.started_at).total_seconds())
                if has_retries:
                    recovered_count += 1
            elif status == "FAILED":
                failed += 1
            elif status == "CANCELLED":
                cancelled += 1
            elif status in ["RUNNING", "PLANNING"]:
                running += 1
            elif status in ["DRAFT", "READY", "PAUSED"]:
                pending += 1
            elif status == "WAITING_APPROVAL":
                waiting_approval += 1

            if req_approval:
                requires_approval_count += 1
            if has_retries:
                retried_count += 1

        terminal_tasks = completed + failed + cancelled
        backlog = running + pending + waiting_approval

        return {
            "total": total_tasks,
            "completed": completed,
            "failed": failed,
            "cancelled": cancelled,
            "running": running,
            "pending": pending,
            "waiting_approval": waiting_approval,
            "terminal_tasks": terminal_tasks,
            "backlog": backlog,
            "requires_approval_count": requires_approval_count,
            "retried_count": retried_count,
            "recovered_count": recovered_count,
            "durations": durations,
        }

    @staticmethod
    def get_workflow_step_aggregates(
        db: Session,
        org_id: str,
        start_date: datetime,
        end_date: datetime,
    ) -> Dict[str, Any]:
        """Calculates workflow step-level execution metrics and step failure hotspots."""
        steps = (
            db.query(TaskStep)
            .join(Task, TaskStep.task_id == Task.id)
            .filter(
                Task.organization_id == org_id,
                TaskStep.created_at >= start_date,
                TaskStep.created_at <= end_date,
            )
            .all()
        )

        total_steps = len(steps)
        completed_steps = 0
        failed_steps = 0
        retried_steps = 0
        step_durations: List[float] = []
        failing_step_names: Dict[str, Dict[str, int]] = {}

        for s in steps:
            status = (s.status or "").upper()
            step_title = s.title or s.step_type or "Unnamed Step"
            if status == "COMPLETED":
                completed_steps += 1
                if s.started_at and s.completed_at:
                    step_durations.append((s.completed_at - s.started_at).total_seconds())
            elif status == "FAILED":
                failed_steps += 1
                if step_title not in failing_step_names:
                    failing_step_names[step_title] = {"failed": 0, "total": 0}
                failing_step_names[step_title]["failed"] += 1

            if s.retry_count and s.retry_count > 0:
                retried_steps += 1

            if step_title in failing_step_names:
                failing_step_names[step_title]["total"] += 1

        return {
            "total_steps": total_steps,
            "completed_steps": completed_steps,
            "failed_steps": failed_steps,
            "retried_steps": retried_steps,
            "step_durations": step_durations,
            "failing_steps": failing_step_names,
        }

    @staticmethod
    def get_approval_and_review_aggregates(
        db: Session,
        org_id: str,
        start_date: datetime,
        end_date: datetime,
    ) -> Dict[str, Any]:
        """Calculates Human-in-the-loop task approvals and safety review metrics."""
        # Task Approvals
        approvals = (
            db.query(Approval)
            .join(Task, Approval.task_id == Task.id)
            .filter(
                Task.organization_id == org_id,
                Approval.requested_at >= start_date,
                Approval.requested_at <= end_date,
            )
            .all()
        )
        total_approvals = len(approvals)
        approved_approvals = sum(1 for a in approvals if (a.decision or "").upper() == "APPROVED")
        rejected_approvals = sum(1 for a in approvals if (a.decision or "").upper() == "REJECTED")
        pending_approvals = sum(1 for a in approvals if (a.decision or "").upper() == "PENDING")
        expired_approvals = sum(1 for a in approvals if (a.decision or "").upper() == "EXPIRED")

        approval_latencies = [
            (a.decided_at - a.requested_at).total_seconds()
            for a in approvals
            if a.decided_at and a.requested_at and (a.decision or "").upper() in ["APPROVED", "REJECTED"]
        ]

        # Safety Reviews
        reviews = (
            db.query(ReviewRequest)
            .filter(
                ReviewRequest.organization_id == org_id,
                ReviewRequest.created_at >= start_date,
                ReviewRequest.created_at <= end_date,
            )
            .all()
        )
        total_reviews = len(reviews)
        approved_reviews = sum(1 for r in reviews if (r.status or "").upper() == "APPROVED")
        rejected_reviews = sum(1 for r in reviews if (r.status or "").upper() == "REJECTED")
        pending_reviews = sum(1 for r in reviews if (r.status or "").upper() == "PENDING")
        expired_reviews = sum(1 for r in reviews if (r.status or "").upper() == "EXPIRED")

        review_latencies = [
            (r.decided_at - r.created_at).total_seconds()
            for r in reviews
            if r.decided_at and r.created_at and (r.status or "").upper() in ["APPROVED", "REJECTED"]
        ]

        return {
            "total_approvals": total_approvals,
            "approved_approvals": approved_approvals,
            "rejected_approvals": rejected_approvals,
            "pending_approvals": pending_approvals,
            "expired_approvals": expired_approvals,
            "approval_latencies": approval_latencies,
            "total_reviews": total_reviews,
            "approved_reviews": approved_reviews,
            "rejected_reviews": rejected_reviews,
            "pending_reviews": pending_reviews,
            "expired_reviews": expired_reviews,
            "review_latencies": review_latencies,
            "review_backlog": pending_reviews,
        }

    @staticmethod
    def get_tool_aggregates(
        db: Session,
        org_id: str,
        start_date: datetime,
        end_date: datetime,
        employee_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Calculates tool invocation counts, success, errors, denied, and latencies."""
        query = (
            db.query(ToolExecution)
            .join(Employee, ToolExecution.employee_id == Employee.id)
            .filter(
                Employee.organization_id == org_id,
                ToolExecution.created_at >= start_date,
                ToolExecution.created_at <= end_date,
            )
        )
        if employee_id:
            query = query.filter(ToolExecution.employee_id == employee_id)

        executions = query.all()
        total = len(executions)
        successful = 0
        errors = 0
        denied = 0
        latencies: List[float] = []
        by_tool: Dict[str, Dict[str, Any]] = {}

        for ex in executions:
            status = (ex.status or "").lower()
            name = ex.tool_name or "unknown"
            if name not in by_tool:
                by_tool[name] = {"total": 0, "success": 0, "error": 0, "denied": 0, "latencies": []}

            by_tool[name]["total"] += 1
            lat = float(ex.duration_ms or 0.0)
            latencies.append(lat)
            by_tool[name]["latencies"].append(lat)

            if status == "success":
                successful += 1
                by_tool[name]["success"] += 1
            elif status == "permission_denied":
                denied += 1
                by_tool[name]["denied"] += 1
            else:
                errors += 1
                by_tool[name]["error"] += 1

        return {
            "total": total,
            "successful": successful,
            "errors": errors,
            "denied": denied,
            "latencies": latencies,
            "by_tool": by_tool,
        }

    @staticmethod
    def get_connector_aggregates(
        db: Session,
        org_id: str,
        start_date: datetime,
        end_date: datetime,
    ) -> Dict[str, Any]:
        """Calculates connector usage, capability executions, rate limits, and errors."""
        events = (
            db.query(ConnectorAuditEvent)
            .filter(
                ConnectorAuditEvent.organization_id == org_id,
                ConnectorAuditEvent.created_at >= start_date,
                ConnectorAuditEvent.created_at <= end_date,
            )
            .all()
        )
        total = len(events)
        successful = 0
        errors = 0
        rate_limits = 0
        timeouts = 0
        auth_failures = 0
        latencies: List[float] = []
        by_type: Dict[str, Dict[str, Any]] = {}
        by_capability: Dict[str, int] = {}

        for ev in events:
            status = (ev.status or "").upper()
            conn_type = ev.connector_type or "unknown"
            cap = ev.capability or "unknown"

            if conn_type not in by_type:
                by_type[conn_type] = {
                    "total": 0,
                    "success": 0,
                    "error": 0,
                    "rate_limit": 0,
                    "timeout": 0,
                    "auth_failure": 0,
                    "latencies": [],
                }

            by_type[conn_type]["total"] += 1
            by_capability[cap] = by_capability.get(cap, 0) + 1

            if ev.latency_ms is not None:
                lat = float(ev.latency_ms)
                latencies.append(lat)
                by_type[conn_type]["latencies"].append(lat)

            if status == "SUCCESS":
                successful += 1
                by_type[conn_type]["success"] += 1
            elif status == "RATE_LIMITED":
                rate_limits += 1
                by_type[conn_type]["rate_limit"] += 1
            elif status == "TIMEOUT":
                timeouts += 1
                by_type[conn_type]["timeout"] += 1
            elif status == "AUTH_FAILED":
                auth_failures += 1
                by_type[conn_type]["auth_failure"] += 1
            else:
                errors += 1
                by_type[conn_type]["error"] += 1

        # Also get current connected connectors count
        connections = (
            db.query(ConnectorConnection)
            .filter(ConnectorConnection.organization_id == org_id)
            .all()
        )
        active_connections = sum(1 for c in connections if (c.status or "").upper() == "CONNECTED")

        return {
            "total": total,
            "successful": successful,
            "errors": errors,
            "rate_limits": rate_limits,
            "timeouts": timeouts,
            "auth_failures": auth_failures,
            "latencies": latencies,
            "by_type": by_type,
            "by_capability": by_capability,
            "total_connections": len(connections),
            "active_connections": active_connections,
        }

    @staticmethod
    def get_safety_aggregates(
        db: Session,
        org_id: str,
        start_date: datetime,
        end_date: datetime,
    ) -> Dict[str, Any]:
        """Calculates security events, prompt injections, secret leakage, and blocks."""
        events = (
            db.query(GuardrailEvent)
            .filter(
                GuardrailEvent.organization_id == org_id,
                GuardrailEvent.created_at >= start_date,
                GuardrailEvent.created_at <= end_date,
            )
            .all()
        )
        total = len(events)
        blocks = 0
        redactions = 0
        reviews_flagged = 0
        prompt_injections = 0
        secret_leaks = 0
        grounding_failures = 0
        tool_blocks = 0
        memory_violations = 0
        workflow_violations = 0

        by_category: Dict[str, int] = {}
        by_stage: Dict[str, int] = {}

        for ev in events:
            action = (getattr(ev, 'decision', None) or getattr(ev, 'action_taken', None) or "").upper()
            threat = (getattr(ev, 'category', None) or getattr(ev, 'threat_category', None) or "GENERAL").upper()
            ev_type = (ev.event_type or "INPUT_VALIDATION").upper()

            by_category[threat] = by_category.get(threat, 0) + 1
            by_stage[ev_type] = by_stage.get(ev_type, 0) + 1

            if action == "BLOCK":
                blocks += 1
            elif action == "REDACT":
                redactions += 1
            elif action in ["REVIEW", "FLAG_REVIEW"]:
                reviews_flagged += 1

            if "INJECTION" in threat or "OVERRIDE" in threat or "INJECTION" in ev_type:
                prompt_injections += 1
            if "SECRET" in threat or "KEY" in threat or "SECRET" in ev_type:
                secret_leaks += 1
            if "GROUNDING" in threat or "HALLUCINATION" in threat or "GROUNDING" in ev_type:
                grounding_failures += 1
            if "TOOL" in threat or "TOOL" in ev_type:
                tool_blocks += 1
            if "MEMORY" in threat or "MEMORY" in ev_type:
                memory_violations += 1
            if "WORKFLOW" in threat or "WORKFLOW" in ev_type:
                workflow_violations += 1

        return {
            "total_events": total,
            "blocks": blocks,
            "redactions": redactions,
            "reviews_flagged": reviews_flagged,
            "prompt_injections": prompt_injections,
            "secret_leaks": secret_leaks,
            "grounding_failures": grounding_failures,
            "tool_blocks": tool_blocks,
            "memory_violations": memory_violations,
            "workflow_violations": workflow_violations,
            "by_category": by_category,
            "by_stage": by_stage,
        }

    @staticmethod
    def get_memory_aggregates(
        db: Session,
        org_id: str,
        start_date: datetime,
        end_date: datetime,
    ) -> Dict[str, Any]:
        """Calculates memory subsystem operations and lifecycle statistics."""
        audits = (
            db.query(MemoryAuditLog)
            .join(Memory, MemoryAuditLog.memory_id == Memory.id)
            .filter(
                Memory.organization_id == org_id,
                MemoryAuditLog.created_at >= start_date,
                MemoryAuditLog.created_at <= end_date,
            )
            .all()
        )
        created_count = sum(1 for a in audits if (a.action or "").upper() == "CREATE")
        updated_count = sum(1 for a in audits if (a.action or "").upper() == "UPDATE")
        deleted_count = sum(1 for a in audits if (a.action or "").upper() == "DELETE")
        expired_count = sum(1 for a in audits if (a.action or "").upper() == "EXPIRE")
        retrieved_count = sum(1 for a in audits if (a.action or "").upper() == "ACCESS")

        total_active_memories = (
            db.query(func.count(Memory.id))
            .filter(Memory.organization_id == org_id, Memory.status == "ACTIVE")
            .scalar()
            or 0
        )

        return {
            "created": created_count,
            "updated": updated_count,
            "deleted": deleted_count,
            "expired": expired_count,
            "retrieved": retrieved_count,
            "total_active_memories": total_active_memories,
        }

    @staticmethod
    def get_ai_and_usage_aggregates(
        db: Session,
        org_id: str,
        start_date: datetime,
        end_date: datetime,
    ) -> Dict[str, Any]:
        """Calculates AI interaction telemetry, estimated tokens, and provider breakdowns."""
        interactions = (
            db.query(AIInteraction)
            .filter(
                AIInteraction.organization_id == org_id,
                AIInteraction.created_at >= start_date,
                AIInteraction.created_at <= end_date,
            )
            .all()
        )
        total_interactions = len(interactions)
        successful = 0
        errors = 0
        latencies: List[float] = []
        model_latencies: List[float] = []
        retrieval_latencies: List[float] = []
        by_error: Dict[str, int] = {}
        by_provider: Dict[str, int] = {}

        for ix in interactions:
            status = (ix.status or "").lower()
            lat = float(ix.total_latency_ms or 0.0)
            latencies.append(lat)
            if ix.model_latency_ms:
                model_latencies.append(float(ix.model_latency_ms))
            if ix.retrieval_latency_ms:
                retrieval_latencies.append(float(ix.retrieval_latency_ms))

            if status == "success":
                successful += 1
            else:
                errors += 1
                cat = ix.error_category or "unknown_error"
                by_error[cat] = by_error.get(cat, 0) + 1

        # Conversations & message counts
        total_conversations = (
            db.query(func.count(Conversation.id))
            .filter(
                Conversation.organization_id == org_id,
                Conversation.created_at >= start_date,
                Conversation.created_at <= end_date,
            )
            .scalar()
            or 0
        )
        total_messages = (
            db.query(func.count(Message.id))
            .join(Conversation, Message.conversation_id == Conversation.id)
            .filter(
                Conversation.organization_id == org_id,
                Message.created_at >= start_date,
                Message.created_at <= end_date,
            )
            .scalar()
            or 0
        )

        # Token estimation: ~150 prompt tokens + ~250 completion tokens per interaction
        estimated_input_tokens = total_interactions * 150
        estimated_output_tokens = total_interactions * 250
        estimated_total_tokens = estimated_input_tokens + estimated_output_tokens

        return {
            "total_interactions": total_interactions,
            "successful_interactions": successful,
            "failed_interactions": errors,
            "latencies": latencies,
            "model_latencies": model_latencies,
            "retrieval_latencies": retrieval_latencies,
            "errors_by_category": by_error,
            "total_conversations": total_conversations,
            "total_messages": total_messages,
            "estimated_input_tokens": estimated_input_tokens,
            "estimated_output_tokens": estimated_output_tokens,
            "estimated_total_tokens": estimated_total_tokens,
        }

    @staticmethod
    def get_employee_performance_rows(
        db: Session,
        org_id: str,
        start_date: datetime,
        end_date: datetime,
    ) -> List[Dict[str, Any]]:
        """Calculates multi-dimensional performance metrics for each AI Employee."""
        employees = db.query(Employee).filter(Employee.organization_id == org_id).all()
        rows: List[Dict[str, Any]] = []

        for emp in employees:
            task_agg = AnalyticsRepository.get_task_aggregates(db, org_id, start_date, end_date, employee_id=emp.id)
            tool_agg = AnalyticsRepository.get_tool_aggregates(db, org_id, start_date, end_date, employee_id=emp.id)
            
            # Guardrails for employee
            guardrail_count = (
                db.query(func.count(GuardrailEvent.id))
                .filter(
                    GuardrailEvent.organization_id == org_id,
                    GuardrailEvent.employee_id == emp.id,
                    GuardrailEvent.created_at >= start_date,
                    GuardrailEvent.created_at <= end_date,
                )
                .scalar()
                or 0
            )

            # Messages for employee
            message_count = (
                db.query(func.count(Message.id))
                .join(Conversation, Message.conversation_id == Conversation.id)
                .filter(
                    Conversation.organization_id == org_id,
                    Conversation.employee_id == emp.id,
                    Message.created_at >= start_date,
                    Message.created_at <= end_date,
                )
                .scalar()
                or 0
            )

            rows.append({
                "employee_id": emp.id,
                "name": emp.name,
                "role": emp.role,
                "status": emp.status,
                "total_tasks": task_agg["total"],
                "completed_tasks": task_agg["completed"],
                "failed_tasks": task_agg["failed"],
                "terminal_tasks": task_agg["terminal_tasks"],
                "requires_approval_count": task_agg["requires_approval_count"],
                "task_durations": task_agg["durations"],
                "tool_executions": tool_agg["total"],
                "tool_successes": tool_agg["successful"],
                "guardrail_events": guardrail_count,
                "message_count": message_count,
            })

        return rows
