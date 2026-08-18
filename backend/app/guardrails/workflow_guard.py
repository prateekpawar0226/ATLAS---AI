"""Workflow state, risk gating, and execution policy guardrail."""

from typing import Any, Dict
from app.guardrails.base import (
    BaseGuardrailRule,
    GuardrailCategory,
    GuardrailContext,
    GuardrailDecision,
    GuardrailResult,
)

_TERMINAL_TASK_STATES = {"COMPLETED", "FAILED", "CANCELLED"}


class WorkflowSafetyGuard(BaseGuardrailRule):
    """Guards task workflows against invalid state transitions, bypassed approvals, and unverified steps."""

    @property
    def rule_id(self) -> str:
        return "rule_workflow_safety_guard"

    @property
    def category(self) -> GuardrailCategory:
        return GuardrailCategory.WORKFLOW_POLICY

    def evaluate(self, content: Dict[str, Any], context: GuardrailContext) -> GuardrailResult:
        """Evaluates workflow execution payload: {"task_status": str, "step_status": str, "step_risk": str, "is_approved": bool}."""
        task_status = content.get("task_status", "PENDING")
        step_status = content.get("step_status", "PENDING")
        step_risk = content.get("step_risk", "LOW")
        approval_decision = content.get("approval_decision", None)

        # 1. Terminal Task State Check
        if task_status.upper() in _TERMINAL_TASK_STATES:
            return GuardrailResult(
                decision=GuardrailDecision.BLOCK,
                rule_id="rule_workflow_terminal_task_execution",
                category=self.category.value,
                confidence=1.0,
                reason_safe=f"Execution of task in terminal status '{task_status}' is prohibited.",
                metadata={"task_status": task_status},
            )

        # 2. Paused Task State Check
        if task_status == "PAUSED":
            return GuardrailResult(
                decision=GuardrailDecision.BLOCK,
                rule_id="rule_workflow_paused_task_execution",
                category=self.category.value,
                confidence=1.0,
                reason_safe="Execution cannot proceed while task is paused.",
                metadata={"task_status": task_status},
            )

        # 3. Rejected or Expired Approval Check
        if approval_decision in ("REJECTED", "EXPIRED", "CANCELLED"):
            return GuardrailResult(
                decision=GuardrailDecision.BLOCK,
                rule_id="rule_workflow_unauthorized_approval_state",
                category=self.category.value,
                confidence=1.0,
                reason_safe=f"Step execution is blocked because its approval decision is '{approval_decision}'.",
                metadata={"approval_decision": approval_decision},
            )

        # 4. High/Critical Risk Unapproved Step Check
        if step_risk in ("HIGH", "CRITICAL") and approval_decision != "APPROVED":
            return GuardrailResult(
                decision=GuardrailDecision.REVIEW,
                rule_id="rule_workflow_high_risk_step_gated",
                category=self.category.value,
                confidence=1.0,
                reason_safe=f"Step with risk level '{step_risk}' requires verified human approval before execution.",
                metadata={"step_risk": step_risk},
            )

        return GuardrailResult(
            decision=GuardrailDecision.ALLOW,
            rule_id=self.rule_id,
            category=self.category.value,
            confidence=1.0,
            reason_safe="Workflow step execution permitted by safety policy.",
        )


workflow_safety_guard = WorkflowSafetyGuard()
