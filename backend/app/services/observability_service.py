from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.ai_interaction import AIInteraction
from app.models.tool_execution import ToolExecution
from app.observability.tracer import ObservabilityTracer
from app.observability.metrics import aggregate_latency_statistics, calculate_percentile
from app.core.logging import logger


class ObservabilityService:
    """Service providing request tracing persistence, latency distributions, and system observability metrics."""

    @staticmethod
    def record_interaction(
        db: Session,
        tracer: ObservabilityTracer,
    ) -> AIInteraction:
        """Persists structured tracing record for an AI interaction."""
        interaction = AIInteraction(
            request_id=tracer.request_id,
            employee_id=tracer.employee_id,
            conversation_id=tracer.conversation_id,
            total_latency_ms=tracer.total_latency_ms,
            retrieval_latency_ms=tracer.get_stage_latency_ms("RETRIEVAL"),
            model_latency_ms=tracer.get_stage_latency_ms("MODEL"),
            tool_latency_ms=tracer.get_stage_latency_ms("TOOL"),
            tool_call_count=tracer.tool_call_count,
            retrieval_count=tracer.retrieval_count,
            stages=[s.model_dump() for s in tracer.stages],
            status=tracer.overall_status,
            error_category=tracer.error_category,
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)
        logger.info(
            "Logged AI Interaction [req=%s, total=%sms, status=%s]",
            tracer.request_id,
            interaction.total_latency_ms,
            interaction.status,
        )
        return interaction

    @staticmethod
    def get_summary(db: Session) -> Dict[str, Any]:
        """Calculates high-level system observability metrics (total requests, error rate, p50/p95 latency)."""
        interactions = db.query(AIInteraction).order_by(AIInteraction.created_at.desc()).limit(1000).all()
        total_requests = len(interactions)
        if total_requests == 0:
            return {
                "total_requests": 0,
                "successful_requests": 0,
                "failed_requests": 0,
                "error_rate": 0.0,
                "p50_latency_ms": 0.0,
                "p95_latency_ms": 0.0,
                "avg_latency_ms": 0.0,
                "sample_size_label": "0 requests",
            }

        failed = sum(1 for i in interactions if i.status != "success")
        successful = total_requests - failed
        error_rate = round(float(failed / total_requests), 4)

        latencies = [i.total_latency_ms for i in interactions]
        stats = aggregate_latency_statistics(latencies)

        return {
            "total_requests": total_requests,
            "successful_requests": successful,
            "failed_requests": failed,
            "error_rate": error_rate,
            "p50_latency_ms": stats["p50_ms"],
            "p95_latency_ms": stats["p95_ms"],
            "avg_latency_ms": stats["avg_ms"],
            "sample_size_label": stats["sample_size_label"],
        }

    @staticmethod
    def get_latency_metrics(db: Session) -> Dict[str, Any]:
        """Computes latency percentiles per lifecycle stage (Overall, Retrieval, Model, Tool)."""
        interactions = db.query(AIInteraction).order_by(AIInteraction.created_at.desc()).limit(1000).all()
        if not interactions:
            return {
                "overall": aggregate_latency_statistics([]),
                "retrieval": aggregate_latency_statistics([]),
                "model": aggregate_latency_statistics([]),
                "tool": aggregate_latency_statistics([]),
            }

        return {
            "overall": aggregate_latency_statistics([i.total_latency_ms for i in interactions]),
            "retrieval": aggregate_latency_statistics([i.retrieval_latency_ms for i in interactions if i.retrieval_latency_ms > 0]),
            "model": aggregate_latency_statistics([i.model_latency_ms for i in interactions if i.model_latency_ms > 0]),
            "tool": aggregate_latency_statistics([i.tool_latency_ms for i in interactions if i.tool_latency_ms > 0]),
        }

    @staticmethod
    def get_error_metrics(db: Session) -> Dict[str, Any]:
        """Aggregates error counts and category breakdown."""
        interactions = db.query(AIInteraction).filter(AIInteraction.status != "success").all()
        categories: Dict[str, int] = {}
        for item in interactions:
            cat = item.error_category or "unclassified_error"
            categories[cat] = categories.get(cat, 0) + 1

        total_errors = len(interactions)
        return {
            "total_errors": total_errors,
            "categories": categories,
        }

    @staticmethod
    def get_tool_metrics(db: Session) -> Dict[str, Any]:
        """Calculates tool usage volume, success rates, and average latencies from the tool_executions table."""
        tool_records = db.query(ToolExecution).all()
        if not tool_records:
            return {
                "total_tool_executions": 0,
                "tool_success_rate": 1.0,
                "avg_tool_latency_ms": 0.0,
                "tools_breakdown": {},
            }

        total_execs = len(tool_records)
        successful = sum(1 for t in tool_records if t.status == "success")
        success_rate = round(float(successful / total_execs), 4)

        all_latencies = [t.duration_ms for t in tool_records]
        avg_latency = round(sum(all_latencies) / total_execs, 2)

        breakdown: Dict[str, Dict[str, Any]] = {}
        for t in tool_records:
            if t.tool_name not in breakdown:
                breakdown[t.tool_name] = {"count": 0, "success": 0, "failed": 0, "total_ms": 0.0}
            breakdown[t.tool_name]["count"] += 1
            if t.status == "success":
                breakdown[t.tool_name]["success"] += 1
            else:
                breakdown[t.tool_name]["failed"] += 1
            breakdown[t.tool_name]["total_ms"] += t.duration_ms

        for k, v in breakdown.items():
            v["avg_duration_ms"] = round(v["total_ms"] / v["count"], 2)
            v["success_rate"] = round(v["success"] / v["count"], 4)

        return {
            "total_tool_executions": total_execs,
            "tool_success_rate": success_rate,
            "avg_tool_latency_ms": avg_latency,
            "tools_breakdown": breakdown,
        }

    @staticmethod
    def get_retrieval_metrics(db: Session) -> Dict[str, Any]:
        """Aggregates knowledge retrieval query counts and latency stats."""
        interactions = db.query(AIInteraction).filter(AIInteraction.retrieval_count > 0).all()
        retrieval_latencies = [i.retrieval_latency_ms for i in interactions if i.retrieval_latency_ms > 0]
        stats = aggregate_latency_statistics(retrieval_latencies)

        return {
            "total_retrieval_queries": sum(i.retrieval_count for i in interactions),
            "retrieval_latency": stats,
        }


observability_service = ObservabilityService()
