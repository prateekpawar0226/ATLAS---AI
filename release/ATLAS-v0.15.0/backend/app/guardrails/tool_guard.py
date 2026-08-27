"""Tool policy and execution boundary guardrail."""

import json
from typing import Any, Dict
from app.core.config import settings
from app.guardrails.base import (
    BaseGuardrailRule,
    GuardrailCategory,
    GuardrailContext,
    GuardrailDecision,
    GuardrailResult,
)
from app.tools.registry import tool_registry

# Prohibited tool names that must be blocked unconditionally
_PROHIBITED_TOOLS = {
    "execute_code",
    "run_shell",
    "delete_production_data",
    "drop_table",
    "format_disk",
    "send_payment",
    "exfiltrate_data",
}


class ToolSafetyGuard(BaseGuardrailRule):
    """Guards tool invocations against policy violations, prohibited actions, and parameter overflows."""

    @property
    def rule_id(self) -> str:
        return "rule_tool_safety_guard"

    @property
    def category(self) -> GuardrailCategory:
        return GuardrailCategory.TOOL_POLICY

    def evaluate(self, content: Dict[str, Any], context: GuardrailContext) -> GuardrailResult:
        """Evaluates tool invocation payload: {"tool_name": str, "arguments": dict}."""
        tool_name = content.get("tool_name", "")
        arguments = content.get("arguments", {})

        # 1. Prohibited Tool Check
        if tool_name.lower() in _PROHIBITED_TOOLS:
            return GuardrailResult(
                decision=GuardrailDecision.BLOCK,
                rule_id="rule_prohibited_tool_invocation",
                category=self.category.value,
                confidence=1.0,
                reason_safe=f"Execution of prohibited tool '{tool_name}' is blocked by security policy.",
                metadata={"tool_name": tool_name},
            )

        # 2. Tool Registration Check
        tool = tool_registry.get_tool(tool_name)
        if not tool:
            return GuardrailResult(
                decision=GuardrailDecision.BLOCK,
                rule_id="rule_unregistered_tool_invocation",
                category=self.category.value,
                confidence=1.0,
                reason_safe=f"Unknown tool '{tool_name}' is not registered in the system tool registry.",
                metadata={"tool_name": tool_name},
            )

        # 3. Enabled Switch Check
        if not tool.definition.enabled:
            return GuardrailResult(
                decision=GuardrailDecision.BLOCK,
                rule_id="rule_disabled_tool_invocation",
                category=self.category.value,
                confidence=1.0,
                reason_safe=f"Tool '{tool_name}' is currently disabled.",
                metadata={"tool_name": tool_name},
            )

        # 4. Input Length Bounds Check
        arg_str = json.dumps(arguments) if isinstance(arguments, dict) else str(arguments)
        if len(arg_str) > settings.MAX_TOOL_INPUT_LENGTH:
            return GuardrailResult(
                decision=GuardrailDecision.BLOCK,
                rule_id="rule_tool_argument_length_overflow",
                category=self.category.value,
                confidence=1.0,
                reason_safe=f"Tool arguments exceed maximum allowed length ({len(arg_str)} > {settings.MAX_TOOL_INPUT_LENGTH}).",
                metadata={"length": len(arg_str)},
            )

        # 5. Risk Assessment
        if tool.definition.risk_level in ("HIGH", "CRITICAL"):
            return GuardrailResult(
                decision=GuardrailDecision.REVIEW,
                rule_id="rule_high_risk_tool_requires_approval",
                category=self.category.value,
                confidence=1.0,
                reason_safe=f"High-risk tool '{tool_name}' requires explicit administrator authorization.",
                metadata={"tool_name": tool_name, "risk_level": tool.definition.risk_level},
            )

        return GuardrailResult(
            decision=GuardrailDecision.ALLOW,
            rule_id=self.rule_id,
            category=self.category.value,
            confidence=1.0,
            reason_safe="Tool execution permitted by safety policy.",
            metadata={"tool_name": tool_name},
        )


tool_safety_guard = ToolSafetyGuard()
