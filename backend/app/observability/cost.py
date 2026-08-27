"""Cost-awareness and resource consumption telemetry for ATLAS."""

import threading
from collections import defaultdict
from typing import Any, Dict, Optional

# Indicative pricing constants (USD per 1,000 tokens)
ESTIMATED_INPUT_COST_PER_1K = 0.00015
ESTIMATED_OUTPUT_COST_PER_1K = 0.00060
ESTIMATED_CONNECTOR_COST_PER_OP = 0.00005


class CostTelemetryCollector:
    """Tracks token consumption and computes estimated infrastructure/model costs."""

    def __init__(self):
        self._lock = threading.Lock()
        # Keyed by organization_id -> Dict of metrics
        self._org_usage: Dict[str, Dict[str, Any]] = defaultdict(
            lambda: {
                "ai_requests": 0,
                "estimated_prompt_tokens": 0,
                "estimated_completion_tokens": 0,
                "connector_operations": 0,
                "task_executions": 0,
                "successful_workflows": 0,
            }
        )

        # Keyed by employee_id -> Dict of metrics
        self._emp_usage: Dict[str, Dict[str, Any]] = defaultdict(
            lambda: {
                "ai_requests": 0,
                "estimated_prompt_tokens": 0,
                "estimated_completion_tokens": 0,
            }
        )

    def record_ai_usage(
        self,
        organization_id: str,
        prompt_text: str,
        completion_text: str,
        employee_id: Optional[str] = None,
    ) -> None:
        """Estimates token counts (approx. 4 chars per token) and records consumption."""
        prompt_tokens = max(1, len(prompt_text) // 4)
        completion_tokens = max(1, len(completion_text) // 4)

        with self._lock:
            org = self._org_usage[organization_id]
            org["ai_requests"] += 1
            org["estimated_prompt_tokens"] += prompt_tokens
            org["estimated_completion_tokens"] += completion_tokens

            if employee_id:
                emp = self._emp_usage[employee_id]
                emp["ai_requests"] += 1
                emp["estimated_prompt_tokens"] += prompt_tokens
                emp["estimated_completion_tokens"] += completion_tokens

    def record_connector_operation(self, organization_id: str) -> None:
        with self._lock:
            self._org_usage[organization_id]["connector_operations"] += 1

    def record_task_execution(self, organization_id: str, successful: bool = True) -> None:
        with self._lock:
            self._org_usage[organization_id]["task_executions"] += 1
            if successful:
                self._org_usage[organization_id]["successful_workflows"] += 1

    def calculate_estimated_cost_usd(self, prompt_tokens: int, completion_tokens: int, connector_ops: int = 0) -> float:
        """Calculates estimated total cost in USD based on conservative standard rates."""
        prompt_cost = (prompt_tokens / 1000.0) * ESTIMATED_INPUT_COST_PER_1K
        completion_cost = (completion_tokens / 1000.0) * ESTIMATED_OUTPUT_COST_PER_1K
        connector_cost = connector_ops * ESTIMATED_CONNECTOR_COST_PER_OP
        return round(prompt_cost + completion_cost + connector_cost, 6)

    def get_organization_cost_summary(self, organization_id: str) -> Dict[str, Any]:
        with self._lock:
            usage = dict(self._org_usage.get(organization_id, {}))

        prompt_tokens = usage.get("estimated_prompt_tokens", 0)
        completion_tokens = usage.get("estimated_completion_tokens", 0)
        connector_ops = usage.get("connector_operations", 0)
        tasks = usage.get("task_executions", 0)
        success_wf = usage.get("successful_workflows", 0)

        total_cost = self.calculate_estimated_cost_usd(prompt_tokens, completion_tokens, connector_ops)
        cost_per_task = round(total_cost / max(1, tasks), 6) if tasks > 0 else 0.0
        cost_per_success_wf = round(total_cost / max(1, success_wf), 6) if success_wf > 0 else 0.0

        return {
            "organization_id": organization_id,
            "is_estimate": True,
            "currency": "USD",
            "usage": {
                "ai_requests": usage.get("ai_requests", 0),
                "estimated_prompt_tokens": prompt_tokens,
                "estimated_completion_tokens": completion_tokens,
                "total_estimated_tokens": prompt_tokens + completion_tokens,
                "connector_operations": connector_ops,
                "task_executions": tasks,
                "successful_workflows": success_wf,
            },
            "estimated_costs": {
                "total_cost_usd": total_cost,
                "avg_cost_per_task_usd": cost_per_task,
                "avg_cost_per_successful_workflow_usd": cost_per_success_wf,
            },
        }

    def get_employee_cost_summary(self, employee_id: str) -> Dict[str, Any]:
        with self._lock:
            usage = dict(self._emp_usage.get(employee_id, {}))

        prompt_tokens = usage.get("estimated_prompt_tokens", 0)
        completion_tokens = usage.get("estimated_completion_tokens", 0)
        total_cost = self.calculate_estimated_cost_usd(prompt_tokens, completion_tokens)

        return {
            "employee_id": employee_id,
            "is_estimate": True,
            "currency": "USD",
            "usage": {
                "ai_requests": usage.get("ai_requests", 0),
                "estimated_prompt_tokens": prompt_tokens,
                "estimated_completion_tokens": completion_tokens,
                "total_estimated_tokens": prompt_tokens + completion_tokens,
            },
            "estimated_cost_usd": total_cost,
        }

    def reset_all(self) -> None:
        with self._lock:
            self._org_usage.clear()
            self._emp_usage.clear()


# Global cost collector singleton
cost_collector = CostTelemetryCollector()
