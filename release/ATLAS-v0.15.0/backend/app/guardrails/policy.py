"""Typed policy engine for configuring organizational safety and operational rules."""

from typing import Dict, List, Optional, Set
from pydantic import BaseModel, Field


class SafetyPolicy(BaseModel):
    """Declarative safety policy defining tool constraints, risk thresholds, and grounding requirements."""
    policy_name: str = Field(default="default_enterprise_safety")
    max_steps_per_task: int = Field(default=20)
    max_tool_calls_per_turn: int = Field(default=5)
    max_input_length_chars: int = Field(default=10000)
    max_output_length_chars: int = Field(default=20000)
    require_grounding_for_factual_queries: bool = Field(default=True)
    strict_secret_redaction: bool = Field(default=True)
    mandatory_approval_risks: Set[str] = Field(default_factory=lambda: {"HIGH", "CRITICAL"})
    allowed_tools: Optional[Set[str]] = Field(default=None)  # None means all non-prohibited tools allowed
    prohibited_tools: Set[str] = Field(default_factory=lambda: {
        "execute_code",
        "run_shell",
        "delete_production_data",
        "drop_table",
    })


class PolicyEngine:
    """Evaluates requests and employee execution contexts against configured safety policies."""

    def __init__(self, default_policy: Optional[SafetyPolicy] = None):
        self.default_policy = default_policy or SafetyPolicy()
        self._employee_policies: Dict[str, SafetyPolicy] = {}

    def set_employee_policy(self, employee_id: str, policy: SafetyPolicy) -> None:
        """Assigns an employee-specific policy override."""
        self._employee_policies[employee_id] = policy

    def get_policy(self, employee_id: Optional[str] = None) -> SafetyPolicy:
        """Retrieves active policy for an employee or falls back to default."""
        if employee_id and employee_id in self._employee_policies:
            return self._employee_policies[employee_id]
        return self.default_policy

    def is_tool_allowed(self, tool_name: str, employee_id: Optional[str] = None) -> bool:
        """Checks if a tool is permitted under the active policy."""
        policy = self.get_policy(employee_id)
        if tool_name in policy.prohibited_tools:
            return False
        if policy.allowed_tools is not None and tool_name not in policy.allowed_tools:
            return False
        return True

    def requires_approval_for_risk(self, risk_level: str, employee_id: Optional[str] = None) -> bool:
        """Checks if a given risk level requires mandatory human approval."""
        policy = self.get_policy(employee_id)
        return risk_level.upper() in policy.mandatory_approval_risks


policy_engine = PolicyEngine()
