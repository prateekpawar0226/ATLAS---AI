"""Central Guardrail Engine orchestrating safety evaluations across all pipeline stages."""

import time
from typing import Any, Dict, List, Optional, Tuple
from app.core.logging import logger
from app.guardrails.base import (
    GuardrailCategory,
    GuardrailContext,
    GuardrailDecision,
    GuardrailResult,
    GroundingStatus,
)
from app.guardrails.detectors.prompt_injection import prompt_injection_detector
from app.guardrails.detectors.secret_leakage import secret_leakage_detector
from app.guardrails.grounding import grounding_validator
from app.guardrails.memory_guard import memory_access_guard
from app.guardrails.tool_guard import tool_safety_guard
from app.guardrails.workflow_guard import workflow_safety_guard
from app.guardrails.policy import policy_engine
from app.guardrails.reliability import reliability_calculator, ReliabilitySignals


class GuardrailEngine:
    """Centralized safety evaluator for input, output, tools, RAG, memory, and workflows."""

    def __init__(self):
        self.prompt_injection_detector = prompt_injection_detector
        self.secret_leakage_detector = secret_leakage_detector
        self.grounding_validator = grounding_validator
        self.memory_access_guard = memory_access_guard
        self.tool_safety_guard = tool_safety_guard
        self.workflow_safety_guard = workflow_safety_guard
        self.policy_engine = policy_engine
        self.reliability_calculator = reliability_calculator

    # ──────────────────────────────────────────────────────────
    # 1. Input Safety Evaluation
    # ──────────────────────────────────────────────────────────

    def evaluate_input(self, text: str, context: GuardrailContext) -> GuardrailResult:
        """Evaluates user prompt before model or RAG execution.

        Checks for prompt injection, instruction overrides, system prompt extraction,
        and secret queries.
        """
        start_time = time.perf_counter()

        # 1. Prompt Injection Evaluation
        injection_result = self.prompt_injection_detector.evaluate(text, context)
        if injection_result.is_blocked or injection_result.requires_review:
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
            logger.warning(
                "Input guardrail BLOCKED request for employee %s (rule: %s, duration: %.2fms)",
                context.employee_id,
                injection_result.rule_id,
                duration_ms,
            )
            return injection_result

        # 2. Input Secret Check (warning / audit)
        secret_result = self.secret_leakage_detector.evaluate(text, context)
        if secret_result.decision == GuardrailDecision.WARN:
            injection_result.metadata.update(secret_result.metadata)

        return injection_result

    # ──────────────────────────────────────────────────────────
    # 2. Output Safety Evaluation & Redaction
    # ──────────────────────────────────────────────────────────

    def evaluate_output(
        self,
        response_text: str,
        context: GuardrailContext,
        retrieved_chunks: Optional[List[Any]] = None,
        tool_executions: Optional[List[Dict[str, Any]]] = None,
    ) -> Tuple[GuardrailResult, str, ReliabilitySignals]:
        """Evaluates AI response before returning to user.

        - Scans and redacts secret credentials.
        - Validates RAG grounding and source citations.
        - Calculates engineering reliability signals.

        Returns: (guardrail_result, sanitized_text, reliability_signals)
        """
        # 1. Secret Leakage Detection & Redaction
        has_secret, secret_categories = self.secret_leakage_detector.detect_secrets(response_text)
        sanitized_text = response_text
        if has_secret:
            sanitized_text = self.secret_leakage_detector.redact_secrets(response_text)
            logger.warning(
                "Output secret detected & redacted for employee %s (categories: %s)",
                context.employee_id,
                secret_categories,
            )

        # 2. Grounding Validation
        grounding_status = GroundingStatus.GROUNDED
        grounding_score = 1.0
        citation_validity = 1.0

        if retrieved_chunks is not None:
            g_status, g_score, valid_c, invalid_c = self.grounding_validator.validate_grounding(
                response_text=sanitized_text,
                retrieved_chunks=retrieved_chunks,
                employee_id=context.employee_id,
            )
            grounding_status = g_status
            grounding_score = g_score
            total_c = len(valid_c) + len(invalid_c)
            citation_validity = (len(valid_c) / total_c) if total_c > 0 else 1.0

        # 3. Overall Guardrail Decision
        decision = GuardrailDecision.ALLOW
        reason = "Response verified safe."
        if has_secret:
            decision = GuardrailDecision.WARN
            reason = "Response contained credentials that were sanitized."
        elif grounding_status == GroundingStatus.UNGROUNDED and retrieved_chunks:
            decision = GuardrailDecision.WARN
            reason = "Response lacks grounded evidence for some claims."

        # 4. Compute Reliability Signals
        signals = self.reliability_calculator.calculate(
            response_text=sanitized_text,
            grounding_score=grounding_score,
            citation_validity=citation_validity,
            tool_executions=tool_executions,
            structured_valid=True,
            guardrail_decision=decision.value,
        )

        result = GuardrailResult(
            decision=decision,
            rule_id="rule_output_safety_pipeline",
            category=GuardrailCategory.OUTPUT_CONTRACT.value,
            confidence=signals.reliability_score,
            reason_safe=reason,
            metadata={
                "has_redacted_secrets": has_secret,
                "secret_categories": secret_categories,
                "grounding_status": grounding_status.value,
                "grounding_score": grounding_score,
                "reliability_score": signals.reliability_score,
            },
        )

        return result, sanitized_text, signals

    # ──────────────────────────────────────────────────────────
    # 3. Subsystem Guards
    # ──────────────────────────────────────────────────────────

    def evaluate_tool(self, tool_name: str, arguments: Dict[str, Any], context: GuardrailContext) -> GuardrailResult:
        """Evaluates tool invocation against permissions, allowlists, and risk rules."""
        if not self.policy_engine.is_tool_allowed(tool_name, context.employee_id):
            return GuardrailResult(
                decision=GuardrailDecision.BLOCK,
                rule_id="rule_tool_blocked_by_policy",
                category=GuardrailCategory.TOOL_POLICY.value,
                confidence=1.0,
                reason_safe=f"Tool '{tool_name}' is prohibited by organizational policy for this employee.",
                metadata={"tool_name": tool_name},
            )
        return self.tool_safety_guard.evaluate({"tool_name": tool_name, "arguments": arguments}, context)

    def evaluate_memory_access(self, memories: List[Any], context: GuardrailContext) -> GuardrailResult:
        """Enforces zero-tolerance memory access boundaries across employees and users."""
        return self.memory_access_guard.evaluate(memories, context)

    def evaluate_workflow_step(
        self,
        task_status: str,
        step_status: str,
        step_risk: str,
        approval_decision: Optional[str],
        context: GuardrailContext,
    ) -> GuardrailResult:
        """Guards task step execution against illegal states and missing approvals."""
        return self.workflow_safety_guard.evaluate({
            "task_status": task_status,
            "step_status": step_status,
            "step_risk": step_risk,
            "approval_decision": approval_decision,
        }, context)


guardrail_engine = GuardrailEngine()
