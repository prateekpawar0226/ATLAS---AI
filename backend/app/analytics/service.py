"""Service layer for Organizational Intelligence, Analytics Aggregation, Insights, and Exports."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple, Union
from sqlalchemy.orm import Session

from app.analytics.exceptions import (
    AnalyticsError,
    AnalyticsPermissionDeniedError,
    InsightNotFoundError,
)
from app.analytics.time_windows import resolve_time_window, get_previous_comparable_period
from app.analytics.repository import AnalyticsRepository
from app.analytics.metrics import (
    calculate_rate,
    calculate_percentiles,
    calculate_employee_effectiveness_score,
    calculate_operational_reliability_score,
    calculate_automation_rate,
)
from app.analytics.trends import compute_trends
from app.analytics.insights import InsightGenerator
from app.analytics.export import AnalyticsExporter
from app.models.insight import Insight


class AnalyticsService:
    """Core analytics engine coordinating metrics computation, trend evaluation, insights, and report generation."""

    @staticmethod
    def get_overview(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates executive dashboard summary across all core business indicators."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        # 1. Employee counts
        emp_counts = AnalyticsRepository.get_employee_counts(db, org_id)

        # 2. Task aggregates
        task_data = AnalyticsRepository.get_task_aggregates(db, org_id, start_dt, end_dt)
        completion_rate = calculate_rate(task_data["completed"], task_data["terminal_tasks"])
        automation_rate = calculate_automation_rate(task_data["completed"], task_data["requires_approval_count"])

        # 3. Tool & Connector & Safety & Review aggregates
        tool_data = AnalyticsRepository.get_tool_aggregates(db, org_id, start_dt, end_dt)
        conn_data = AnalyticsRepository.get_connector_aggregates(db, org_id, start_dt, end_dt)
        safety_data = AnalyticsRepository.get_safety_aggregates(db, org_id, start_dt, end_dt)
        review_data = AnalyticsRepository.get_approval_and_review_aggregates(db, org_id, start_dt, end_dt)
        ai_data = AnalyticsRepository.get_ai_and_usage_aggregates(db, org_id, start_dt, end_dt)
        step_data = AnalyticsRepository.get_workflow_step_aggregates(db, org_id, start_dt, end_dt)

        # 4. Component reliability rates
        ai_rel = calculate_rate(ai_data["successful_interactions"], ai_data["total_interactions"], default=1.0)
        wf_rel = calculate_rate(step_data["completed_steps"], step_data["total_steps"], default=1.0)
        tool_rel = calculate_rate(tool_data["successful"], tool_data["total"], default=1.0)
        conn_rel = calculate_rate(conn_data["successful"], conn_data["total"], default=1.0)
        safety_rel = 1.0 - calculate_rate(safety_data["blocks"], max(1, ai_data["total_interactions"] + task_data["total"]), default=0.0)

        reliability_score = calculate_operational_reliability_score(
            ai_rel, wf_rel, tool_rel, conn_rel, safety_rel
        )

        # 5. Evaluate and sync deterministic insights
        evaluated_insights = InsightGenerator.evaluate_rules(
            org_id=org_id,
            task_data=task_data,
            step_data=step_data,
            approval_data=review_data,
            tool_data=tool_data,
            connector_data=conn_data,
            safety_data=safety_data,
            reliability_score=reliability_score,
            automation_rate=automation_rate,
        )
        active_insights = InsightGenerator.sync_insights_to_db(db, org_id, evaluated_insights)
        active_insights_count = len(active_insights)

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "total_ai_employees": emp_counts["total"],
            "active_ai_employees": emp_counts["active"],
            "archived_ai_employees": emp_counts["archived"],
            "total_tasks": task_data["total"],
            "completed_tasks": task_data["completed"],
            "failed_tasks": task_data["failed"],
            "running_tasks": task_data["running"],
            "task_backlog": task_data["backlog"],
            "task_completion_rate": completion_rate,
            "automation_rate": automation_rate,
            "operational_reliability_score": reliability_score,
            "total_conversations": ai_data["total_conversations"],
            "total_messages": ai_data["total_messages"],
            "total_tool_executions": tool_data["total"],
            "total_connector_executions": conn_data["total"],
            "total_guardrail_events": safety_data["total_events"],
            "pending_reviews": review_data["pending_reviews"],
            "active_insights_count": active_insights_count,
        }

    @staticmethod
    def get_tasks_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates task completion, failure, cancellation, retry, and throughput metrics."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        task_data = AnalyticsRepository.get_task_aggregates(db, org_id, start_dt, end_dt)
        review_data = AnalyticsRepository.get_approval_and_review_aggregates(db, org_id, start_dt, end_dt)

        terminal = task_data["terminal_tasks"]
        completion_rate = calculate_rate(task_data["completed"], terminal)
        failure_rate = calculate_rate(task_data["failed"], terminal)
        cancellation_rate = calculate_rate(task_data["cancelled"], terminal)

        total_decided_approvals = review_data["approved_approvals"] + review_data["rejected_approvals"]
        approval_rate = calculate_rate(review_data["approved_approvals"], total_decided_approvals, default=1.0)

        retry_rate = calculate_rate(task_data["retried_count"], task_data["total"])
        recovery_rate = calculate_rate(task_data["recovered_count"], task_data["retried_count"], default=1.0)

        duration_stats = calculate_percentiles(task_data["durations"])
        days_span = max(1.0, (end_dt - start_dt).total_seconds() / 86400.0)
        throughput = round(task_data["completed"] / days_span, 2)

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "total_tasks": task_data["total"],
            "completed_tasks": task_data["completed"],
            "failed_tasks": task_data["failed"],
            "cancelled_tasks": task_data["cancelled"],
            "running_tasks": task_data["running"],
            "pending_tasks": task_data["pending"],
            "waiting_approval_tasks": task_data["waiting_approval"],
            "completion_rate": completion_rate,
            "failure_rate": failure_rate,
            "cancellation_rate": cancellation_rate,
            "approval_rate": approval_rate,
            "retry_rate": retry_rate,
            "recovery_rate": recovery_rate,
            "backlog": task_data["backlog"],
            "throughput_per_day": throughput,
            "avg_completion_time_seconds": duration_stats["avg"],
            "median_completion_time_seconds": duration_stats["median"],
            "p95_completion_time_seconds": duration_stats["p95"],
        }

    @staticmethod
    def get_employees_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates multi-dimensional employee performance and effectiveness scores."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        raw_rows = AnalyticsRepository.get_employee_performance_rows(db, org_id, start_dt, end_dt)
        processed: List[Dict[str, Any]] = []

        for r in raw_rows:
            terminal = r["terminal_tasks"]
            comp_rate = calculate_rate(r["completed_tasks"], terminal)
            fail_rate = calculate_rate(r["failed_tasks"], terminal)
            tool_succ_rate = calculate_rate(r["tool_successes"], r["tool_executions"], default=1.0)
            guardrail_rate = calculate_rate(r["guardrail_events"], max(1, r["total_tasks"] + r["message_count"]))
            approval_eff = 1.0 - calculate_rate(r["requires_approval_count"], max(1, r["total_tasks"]))

            eff_score = calculate_employee_effectiveness_score(
                completion_rate=comp_rate,
                failure_rate=fail_rate,
                tool_success_rate=tool_succ_rate,
                guardrail_incident_rate=guardrail_rate,
                approval_efficiency=approval_eff,
            )

            dur_stats = calculate_percentiles(r["task_durations"])

            processed.append({
                "employee_id": r["employee_id"],
                "name": r["name"],
                "role": r["role"],
                "status": r["status"],
                "total_tasks": r["total_tasks"],
                "completed_tasks": r["completed_tasks"],
                "failed_tasks": r["failed_tasks"],
                "completion_rate": comp_rate,
                "failure_rate": fail_rate,
                "avg_duration_seconds": dur_stats["avg"],
                "tool_executions": r["tool_executions"],
                "tool_success_rate": tool_succ_rate,
                "guardrail_events": r["guardrail_events"],
                "message_count": r["message_count"],
                "effectiveness_score": eff_score,
            })

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "employees": processed,
            "total_count": len(processed),
        }

    @staticmethod
    def get_workflows_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates workflow step-level execution metrics and step failure hotspots."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        step_data = AnalyticsRepository.get_workflow_step_aggregates(db, org_id, start_dt, end_dt)
        total = step_data["total_steps"]
        step_succ = calculate_rate(step_data["completed_steps"], total, default=1.0)
        step_retry = calculate_rate(step_data["retried_steps"], total, default=0.0)
        dur_stats = calculate_percentiles(step_data["step_durations"])

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "total_steps": total,
            "completed_steps": step_data["completed_steps"],
            "failed_steps": step_data["failed_steps"],
            "step_success_rate": step_succ,
            "step_retry_rate": step_retry,
            "avg_step_duration_seconds": dur_stats["avg"],
            "median_step_duration_seconds": dur_stats["median"],
            "p95_step_duration_seconds": dur_stats["p95"],
            "frequently_failing_steps": step_data["failing_steps"],
        }

    @staticmethod
    def get_tools_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates tool usage, error rates, permission blocks, and execution latencies."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        tool_data = AnalyticsRepository.get_tool_aggregates(db, org_id, start_dt, end_dt)
        total = tool_data["total"]
        succ_rate = calculate_rate(tool_data["successful"], total, default=1.0)
        lat_stats = calculate_percentiles(tool_data["latencies"])

        # Format by_tool summary
        by_tool_formatted: Dict[str, Any] = {}
        for t_name, t_info in tool_data["by_tool"].items():
            t_lat = calculate_percentiles(t_info["latencies"])
            by_tool_formatted[t_name] = {
                "total": t_info["total"],
                "success": t_info["success"],
                "error": t_info["error"],
                "denied": t_info["denied"],
                "success_rate": calculate_rate(t_info["success"], t_info["total"], default=1.0),
                "avg_latency_ms": t_lat["avg"],
            }

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "total_invocations": total,
            "successful_calls": tool_data["successful"],
            "failed_calls": tool_data["errors"],
            "denied_calls": tool_data["denied"],
            "success_rate": succ_rate,
            "avg_latency_ms": lat_stats["avg"],
            "median_latency_ms": lat_stats["median"],
            "p95_latency_ms": lat_stats["p95"],
            "by_tool": by_tool_formatted,
        }

    @staticmethod
    def get_connectors_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates connector usage, rate-limiting events, timeouts, and latency percentiles."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        conn_data = AnalyticsRepository.get_connector_aggregates(db, org_id, start_dt, end_dt)
        total = conn_data["total"]
        succ_rate = calculate_rate(conn_data["successful"], total, default=1.0)
        lat_stats = calculate_percentiles(conn_data["latencies"])

        by_type_formatted: Dict[str, Any] = {}
        for c_type, c_info in conn_data["by_type"].items():
            c_lat = calculate_percentiles(c_info["latencies"])
            by_type_formatted[c_type] = {
                "total": c_info["total"],
                "success": c_info["success"],
                "error": c_info["error"],
                "rate_limit": c_info["rate_limit"],
                "timeout": c_info["timeout"],
                "auth_failure": c_info["auth_failure"],
                "success_rate": calculate_rate(c_info["success"], c_info["total"], default=1.0),
                "avg_latency_ms": c_lat["avg"],
            }

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "total_operations": total,
            "successful_operations": conn_data["successful"],
            "failures": conn_data["errors"],
            "rate_limit_events": conn_data["rate_limits"],
            "timeout_events": conn_data["timeouts"],
            "auth_failures": conn_data["auth_failures"],
            "success_rate": succ_rate,
            "avg_latency_ms": lat_stats["avg"],
            "median_latency_ms": lat_stats["median"],
            "p95_latency_ms": lat_stats["p95"],
            "active_connections": conn_data["active_connections"],
            "by_type": by_type_formatted,
            "by_capability": conn_data["by_capability"],
        }

    @staticmethod
    def get_safety_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates security events, prompt injection detections, secret leaks, and review queues."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        safety_data = AnalyticsRepository.get_safety_aggregates(db, org_id, start_dt, end_dt)
        ai_data = AnalyticsRepository.get_ai_and_usage_aggregates(db, org_id, start_dt, end_dt)

        block_rate = calculate_rate(safety_data["blocks"], max(1, safety_data["total_events"]))

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "total_events": safety_data["total_events"],
            "blocks": safety_data["blocks"],
            "redactions": safety_data["redactions"],
            "reviews_flagged": safety_data["reviews_flagged"],
            "prompt_injections": safety_data["prompt_injections"],
            "secret_leaks": safety_data["secret_leaks"],
            "grounding_failures": safety_data["grounding_failures"],
            "tool_blocks": safety_data["tool_blocks"],
            "memory_violations": safety_data["memory_violations"],
            "workflow_violations": safety_data["workflow_violations"],
            "guardrail_block_rate": block_rate,
            "by_category": safety_data["by_category"],
            "by_stage": safety_data["by_stage"],
        }

    @staticmethod
    def get_memory_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates memory subsystem operations without exposing sensitive memory text."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        mem_data = AnalyticsRepository.get_memory_aggregates(db, org_id, start_dt, end_dt)

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "created": mem_data["created"],
            "updated": mem_data["updated"],
            "deleted": mem_data["deleted"],
            "expired": mem_data["expired"],
            "retrieved": mem_data["retrieved"],
            "total_active_memories": mem_data["total_active_memories"],
        }

    @staticmethod
    def get_reviews_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates Human-in-the-loop review queue and approval latency statistics."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        review_data = AnalyticsRepository.get_approval_and_review_aggregates(db, org_id, start_dt, end_dt)
        total = review_data["total_reviews"]
        decided = review_data["approved_reviews"] + review_data["rejected_reviews"]
        approval_rate = calculate_rate(review_data["approved_reviews"], decided, default=1.0)
        rejection_rate = calculate_rate(review_data["rejected_reviews"], decided, default=0.0)
        lat_stats = calculate_percentiles(review_data["review_latencies"])

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "total_reviews": total,
            "approved": review_data["approved_reviews"],
            "rejected": review_data["rejected_reviews"],
            "pending": review_data["pending_reviews"],
            "expired": review_data["expired_reviews"],
            "approval_rate": approval_rate,
            "rejection_rate": rejection_rate,
            "review_backlog": review_data["review_backlog"],
            "avg_review_duration_seconds": lat_stats["avg"],
        }

    @staticmethod
    def get_reliability_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates the composite ATLAS Operational Reliability Score and sub-component breakdown."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        ai_data = AnalyticsRepository.get_ai_and_usage_aggregates(db, org_id, start_dt, end_dt)
        step_data = AnalyticsRepository.get_workflow_step_aggregates(db, org_id, start_dt, end_dt)
        tool_data = AnalyticsRepository.get_tool_aggregates(db, org_id, start_dt, end_dt)
        conn_data = AnalyticsRepository.get_connector_aggregates(db, org_id, start_dt, end_dt)
        safety_data = AnalyticsRepository.get_safety_aggregates(db, org_id, start_dt, end_dt)
        task_data = AnalyticsRepository.get_task_aggregates(db, org_id, start_dt, end_dt)

        ai_rel = calculate_rate(ai_data["successful_interactions"], ai_data["total_interactions"], default=1.0)
        wf_rel = calculate_rate(step_data["completed_steps"], step_data["total_steps"], default=1.0)
        tool_rel = calculate_rate(tool_data["successful"], tool_data["total"], default=1.0)
        conn_rel = calculate_rate(conn_data["successful"], conn_data["total"], default=1.0)
        safety_rel = 1.0 - calculate_rate(safety_data["blocks"], max(1, ai_data["total_interactions"] + task_data["total"]), default=0.0)

        reliability_score = calculate_operational_reliability_score(
            ai_rel, wf_rel, tool_rel, conn_rel, safety_rel
        )
        lat_stats = calculate_percentiles(ai_data["latencies"])

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "operational_reliability_score": reliability_score,
            "ai_reliability_rate": ai_rel,
            "workflow_reliability_rate": wf_rel,
            "tool_reliability_rate": tool_rel,
            "connector_reliability_rate": conn_rel,
            "safety_reliability_rate": safety_rel,
            "avg_ai_latency_ms": lat_stats["avg"],
            "median_ai_latency_ms": lat_stats["median"],
            "p95_ai_latency_ms": lat_stats["p95"],
            "ai_error_categories": ai_data["errors_by_category"],
        }

    @staticmethod
    def get_usage_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates estimated token usage and interaction totals (clearly marked ESTIMATED)."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        window_name = window or "custom"

        ai_data = AnalyticsRepository.get_ai_and_usage_aggregates(db, org_id, start_dt, end_dt)
        tool_data = AnalyticsRepository.get_tool_aggregates(db, org_id, start_dt, end_dt)
        conn_data = AnalyticsRepository.get_connector_aggregates(db, org_id, start_dt, end_dt)

        return {
            "time_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "total_interactions": ai_data["total_interactions"],
            "estimated_input_tokens": ai_data["estimated_input_tokens"],
            "estimated_output_tokens": ai_data["estimated_output_tokens"],
            "estimated_total_tokens": ai_data["estimated_total_tokens"],
            "total_tool_executions": tool_data["total"],
            "total_connector_operations": conn_data["total"],
            "estimation_notice": "ESTIMATED: Token usage calculated via deterministic character approximation.",
        }

    @staticmethod
    def get_trends_analytics(
        db: Session,
        org_id: str,
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """Calculates period-over-period trend analysis for core performance KPIs."""
        start_dt, end_dt = resolve_time_window(window, start_date, end_date)
        prev_start_dt, prev_end_dt = get_previous_comparable_period(start_dt, end_dt)
        window_name = window or "custom"

        # Current period metrics
        cur_tasks = AnalyticsRepository.get_task_aggregates(db, org_id, start_dt, end_dt)
        cur_ai = AnalyticsRepository.get_ai_and_usage_aggregates(db, org_id, start_dt, end_dt)
        cur_tools = AnalyticsRepository.get_tool_aggregates(db, org_id, start_dt, end_dt)
        cur_safety = AnalyticsRepository.get_safety_aggregates(db, org_id, start_dt, end_dt)
        cur_conn = AnalyticsRepository.get_connector_aggregates(db, org_id, start_dt, end_dt)
        cur_reviews = AnalyticsRepository.get_approval_and_review_aggregates(db, org_id, start_dt, end_dt)

        # Previous period metrics
        prev_tasks = AnalyticsRepository.get_task_aggregates(db, org_id, prev_start_dt, prev_end_dt)
        prev_ai = AnalyticsRepository.get_ai_and_usage_aggregates(db, org_id, prev_start_dt, prev_end_dt)
        prev_tools = AnalyticsRepository.get_tool_aggregates(db, org_id, prev_start_dt, prev_end_dt)
        prev_safety = AnalyticsRepository.get_safety_aggregates(db, org_id, prev_start_dt, prev_end_dt)
        prev_conn = AnalyticsRepository.get_connector_aggregates(db, org_id, prev_start_dt, prev_end_dt)
        prev_reviews = AnalyticsRepository.get_approval_and_review_aggregates(db, org_id, prev_start_dt, prev_end_dt)

        cur_metrics = {
            "total_tasks": float(cur_tasks["total"]),
            "completed_tasks": float(cur_tasks["completed"]),
            "failed_tasks": float(cur_tasks["failed"]),
            "task_completion_rate": calculate_rate(cur_tasks["completed"], cur_tasks["terminal_tasks"]),
            "total_ai_interactions": float(cur_ai["total_interactions"]),
            "total_tool_executions": float(cur_tools["total"]),
            "total_connector_operations": float(cur_conn["total"]),
            "security_events": float(cur_safety["total_events"]),
            "pending_reviews": float(cur_reviews["pending_reviews"]),
        }

        prev_metrics = {
            "total_tasks": float(prev_tasks["total"]),
            "completed_tasks": float(prev_tasks["completed"]),
            "failed_tasks": float(prev_tasks["failed"]),
            "task_completion_rate": calculate_rate(prev_tasks["completed"], prev_tasks["terminal_tasks"]),
            "total_ai_interactions": float(prev_ai["total_interactions"]),
            "total_tool_executions": float(prev_tools["total"]),
            "total_connector_operations": float(prev_conn["total"]),
            "security_events": float(prev_safety["total_events"]),
            "pending_reviews": float(prev_reviews["pending_reviews"]),
        }

        trends = compute_trends(cur_metrics, prev_metrics)

        return {
            "current_window": window_name,
            "start_date": start_dt,
            "end_date": end_dt,
            "previous_start_date": prev_start_dt,
            "previous_end_date": prev_end_dt,
            "trends": trends,
        }

    @staticmethod
    def get_insights(
        db: Session,
        org_id: str,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        limit: int = 50,
    ) -> List[Insight]:
        """Returns organizational insights for the organization."""
        return InsightGenerator.list_insights(db, org_id, status, severity, limit)

    @staticmethod
    def update_insight_status(
        db: Session,
        org_id: str,
        insight_id: str,
        new_status: str,
    ) -> Insight:
        """Updates insight status (ACTIVE, ACKNOWLEDGED, DISMISSED) with tenant scoping."""
        return InsightGenerator.update_insight_status(db, org_id, insight_id, new_status)

    @staticmethod
    def export_analytics(
        db: Session,
        org_id: str,
        category: str,
        format_type: str = "json",
        window: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> Union[str, Dict[str, Any]]:
        """Generates sanitized, bounded CSV or JSON export of specified analytics category."""
        cat = (category or "overview").lower()

        if cat == "overview":
            data = AnalyticsService.get_overview(db, org_id, window, start_date, end_date)
        elif cat == "tasks":
            data = AnalyticsService.get_tasks_analytics(db, org_id, window, start_date, end_date)
        elif cat == "employees":
            emp_res = AnalyticsService.get_employees_analytics(db, org_id, window, start_date, end_date)
            data = emp_res["employees"]
        elif cat == "workflows":
            data = AnalyticsService.get_workflows_analytics(db, org_id, window, start_date, end_date)
        elif cat == "tools":
            data = AnalyticsService.get_tools_analytics(db, org_id, window, start_date, end_date)
        elif cat == "connectors":
            data = AnalyticsService.get_connectors_analytics(db, org_id, window, start_date, end_date)
        elif cat == "safety":
            data = AnalyticsService.get_safety_analytics(db, org_id, window, start_date, end_date)
        elif cat == "memory":
            data = AnalyticsService.get_memory_analytics(db, org_id, window, start_date, end_date)
        elif cat == "reviews":
            data = AnalyticsService.get_reviews_analytics(db, org_id, window, start_date, end_date)
        elif cat == "reliability":
            data = AnalyticsService.get_reliability_analytics(db, org_id, window, start_date, end_date)
        elif cat == "usage":
            data = AnalyticsService.get_usage_analytics(db, org_id, window, start_date, end_date)
        elif cat == "insights":
            insights = AnalyticsService.get_insights(db, org_id, limit=200)
            data = [
                {
                    "id": i.id,
                    "type": i.type,
                    "severity": i.severity,
                    "title": i.title,
                    "description": i.description,
                    "status": i.status,
                    "created_at": i.created_at.isoformat() if i.created_at else None,
                }
                for i in insights
            ]
        else:
            data = AnalyticsService.get_overview(db, org_id, window, start_date, end_date)

        return AnalyticsExporter.export_data(category=cat, data=data, format_type=format_type)
