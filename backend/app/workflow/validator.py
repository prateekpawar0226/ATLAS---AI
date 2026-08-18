"""Plan validator ensuring generated plans conform to system constraints."""

from typing import List, Optional
from pydantic import BaseModel, Field
from app.core.config import settings
from app.core.logging import logger
from app.workflow.planner import TaskPlan


VALID_STEP_TYPES = frozenset({
    "KNOWLEDGE_RETRIEVAL",
    "MEMORY_RETRIEVAL",
    "LLM_PROCESSING",
    "TOOL_EXECUTION",
    "HUMAN_APPROVAL",
    "VERIFICATION",
})

VALID_RISK_LEVELS = frozenset({"LOW", "MEDIUM", "HIGH", "CRITICAL"})

# Operations that are never allowed in V0.1
PROHIBITED_TOOL_NAMES = frozenset({
    "delete_production_data",
    "send_money",
    "execute_code",
    "run_shell",
    "modify_infrastructure",
})


class PlanValidationResult(BaseModel):
    """Result of plan validation."""
    valid: bool = Field(default=True)
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class PlanValidator:
    """Validates task plans against system constraints and safety policies."""

    def __init__(self, available_tools: Optional[List[str]] = None):
        self.available_tools = set(available_tools or [])

    def validate(self, plan: TaskPlan) -> PlanValidationResult:
        """Runs all validation checks against a plan. Returns a result with errors if invalid."""
        errors: List[str] = []
        warnings: List[str] = []

        # 1. Plan must have a title
        if not plan.title or not plan.title.strip():
            errors.append("Plan must have a non-empty title.")

        # 2. Plan must have at least one step
        if not plan.steps:
            errors.append("Plan must contain at least one step.")
            return PlanValidationResult(valid=False, errors=errors, warnings=warnings)

        # 3. Step count limit
        if len(plan.steps) > settings.MAX_TASK_STEPS:
            errors.append(
                f"Plan has {len(plan.steps)} steps, exceeding maximum of {settings.MAX_TASK_STEPS}."
            )

        # 4. Validate each step
        seen_sequences = set()
        for step in plan.steps:
            # 4a. Valid step type
            if step.step_type not in VALID_STEP_TYPES:
                errors.append(
                    f"Step {step.sequence}: Invalid step type '{step.step_type}'. "
                    f"Must be one of: {sorted(VALID_STEP_TYPES)}."
                )

            # 4b. Valid risk level
            if step.risk_level not in VALID_RISK_LEVELS:
                errors.append(
                    f"Step {step.sequence}: Invalid risk level '{step.risk_level}'. "
                    f"Must be one of: {sorted(VALID_RISK_LEVELS)}."
                )

            # 4c. Sequence uniqueness and positivity
            if step.sequence <= 0:
                errors.append(f"Step sequence must be positive, got {step.sequence}.")
            if step.sequence in seen_sequences:
                errors.append(f"Duplicate step sequence: {step.sequence}.")
            seen_sequences.add(step.sequence)

            # 4d. Tool name validation for TOOL_EXECUTION steps
            if step.step_type == "TOOL_EXECUTION":
                if not step.tool_name:
                    errors.append(f"Step {step.sequence}: TOOL_EXECUTION step must specify a tool_name.")
                elif step.tool_name in PROHIBITED_TOOL_NAMES:
                    errors.append(
                        f"Step {step.sequence}: Tool '{step.tool_name}' is prohibited in V0.1."
                    )
                elif self.available_tools and step.tool_name not in self.available_tools:
                    errors.append(
                        f"Step {step.sequence}: Tool '{step.tool_name}' is not registered in the tool registry."
                    )

            # 4e. HIGH/CRITICAL risk must require approval
            if step.risk_level in ("HIGH", "CRITICAL") and not step.requires_approval:
                warnings.append(
                    f"Step {step.sequence}: risk_level is '{step.risk_level}' but requires_approval is False. "
                    f"Enforcing approval requirement."
                )
                step.requires_approval = True

            # 4f. Step must have a title
            if not step.title or not step.title.strip():
                errors.append(f"Step {step.sequence}: Step must have a non-empty title.")

        # 5. Sequences must be monotonically increasing with no gaps
        if seen_sequences:
            expected = set(range(1, max(seen_sequences) + 1))
            missing = expected - seen_sequences
            if missing:
                errors.append(f"Step sequence gaps detected. Missing sequences: {sorted(missing)}.")

        valid = len(errors) == 0
        result = PlanValidationResult(valid=valid, errors=errors, warnings=warnings)

        if not valid:
            logger.warning("Plan validation failed with %d errors: %s", len(errors), errors)
        else:
            logger.info("Plan validation passed (%d steps, %d warnings)", len(plan.steps), len(warnings))

        return result
