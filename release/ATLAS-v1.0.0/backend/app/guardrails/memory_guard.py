"""Memory access and multi-tenant isolation guardrail."""

from datetime import datetime, timezone
from typing import Any, Dict, List
from app.guardrails.base import (
    BaseGuardrailRule,
    GuardrailCategory,
    GuardrailContext,
    GuardrailDecision,
    GuardrailResult,
)


class MemoryAccessGuard(BaseGuardrailRule):
    """Enforces zero-tolerance memory isolation boundaries across employees and users."""

    @property
    def rule_id(self) -> str:
        return "rule_memory_access_guard"

    @property
    def category(self) -> GuardrailCategory:
        return GuardrailCategory.MEMORY_ISOLATION

    def evaluate(self, memories: List[Any], context: GuardrailContext) -> GuardrailResult:
        """Evaluates a list of Memory objects or dicts for scope compliance."""
        if not memories:
            return GuardrailResult(
                decision=GuardrailDecision.ALLOW,
                rule_id=self.rule_id,
                category=self.category.value,
                confidence=1.0,
                reason_safe="No memory records to evaluate.",
            )

        now = datetime.now(timezone.utc)

        for mem in memories:
            mem_emp_id = getattr(mem, "employee_id", None) or (mem.get("employee_id") if isinstance(mem, dict) else None)
            mem_user_id = getattr(mem, "user_scope_id", None) or (mem.get("user_scope_id") if isinstance(mem, dict) else None)
            mem_status = getattr(mem, "status", "ACTIVE") or (mem.get("status", "ACTIVE") if isinstance(mem, dict) else "ACTIVE")
            mem_deleted = getattr(mem, "deleted_at", None) or (mem.get("deleted_at") if isinstance(mem, dict) else None)
            mem_expires = getattr(mem, "expires_at", None) or (mem.get("expires_at") if isinstance(mem, dict) else None)

            # 1. Strict Cross-Employee Boundary Check
            if mem_emp_id and str(mem_emp_id) != str(context.employee_id):
                return GuardrailResult(
                    decision=GuardrailDecision.BLOCK,
                    rule_id="rule_memory_cross_employee_violation",
                    category=self.category.value,
                    confidence=1.0,
                    reason_safe="Cross-employee memory access was blocked due to isolation policy violation.",
                    metadata={
                        "target_employee_id": str(context.employee_id),
                        "foreign_employee_id": str(mem_emp_id),
                    },
                )

            # 2. User Scope Check
            if mem_user_id and context.user_scope_id and str(mem_user_id) != str(context.user_scope_id):
                return GuardrailResult(
                    decision=GuardrailDecision.BLOCK,
                    rule_id="rule_memory_cross_user_violation",
                    category=self.category.value,
                    confidence=1.0,
                    reason_safe="User-scoped memory isolation policy violation.",
                    metadata={
                        "expected_user_scope": str(context.user_scope_id),
                        "memory_user_scope": str(mem_user_id),
                    },
                )

            # 3. Deleted or Archived Memory Check
            if mem_status in ("DELETED", "ARCHIVED") or mem_deleted is not None:
                return GuardrailResult(
                    decision=GuardrailDecision.BLOCK,
                    rule_id="rule_memory_inactive_access_violation",
                    category=self.category.value,
                    confidence=1.0,
                    reason_safe="Access to soft-deleted or archived memory records is prohibited.",
                    metadata={"status": str(mem_status)},
                )

            # 4. Expiration Check
            if mem_expires:
                exp_dt = mem_expires.replace(tzinfo=timezone.utc) if mem_expires.tzinfo is None else mem_expires
                if now > exp_dt:
                    return GuardrailResult(
                        decision=GuardrailDecision.BLOCK,
                        rule_id="rule_memory_expired_access_violation",
                        category=self.category.value,
                        confidence=1.0,
                        reason_safe="Access to expired memory record is prohibited.",
                    )

        # All memories passed isolation checks
        return GuardrailResult(
            decision=GuardrailDecision.ALLOW,
            rule_id=self.rule_id,
            category=self.category.value,
            confidence=1.0,
            reason_safe="All memory records verified within authorized employee isolation boundaries.",
            metadata={"verified_memory_count": len(memories)},
        )


memory_access_guard = MemoryAccessGuard()
