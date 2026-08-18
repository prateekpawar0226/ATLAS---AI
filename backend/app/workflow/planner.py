"""Deterministic task planner for decomposing user requests into structured step plans."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from app.core.logging import logger


class PlannedStep(BaseModel):
    """A single planned step in a task workflow."""
    sequence: int = Field(..., description="Execution order (1-indexed)")
    title: str = Field(..., description="Brief step title")
    description: str = Field(default="", description="Step description")
    step_type: str = Field(..., description="Step type: KNOWLEDGE_RETRIEVAL, MEMORY_RETRIEVAL, LLM_PROCESSING, TOOL_EXECUTION, HUMAN_APPROVAL, VERIFICATION")
    tool_name: Optional[str] = Field(default=None, description="Tool name if step_type is TOOL_EXECUTION")
    requires_approval: bool = Field(default=False, description="Whether this step requires human approval")
    risk_level: str = Field(default="LOW", description="Risk level: LOW, MEDIUM, HIGH, CRITICAL")
    input_reference: Dict[str, Any] = Field(default_factory=dict, description="Input data or references for the step")


class TaskPlan(BaseModel):
    """Complete structured plan for a task."""
    title: str = Field(..., description="Plan title")
    description: str = Field(default="", description="Plan description")
    steps: List[PlannedStep] = Field(default_factory=list, description="Ordered list of planned steps")


class BaseTaskPlanner(ABC):
    """Abstract base class for task planners."""

    @abstractmethod
    def generate_plan(
        self,
        request: str,
        employee_name: str,
        employee_role: str,
        available_tools: List[str],
    ) -> TaskPlan:
        """Generates a structured task plan from a user request."""
        pass


# Keyword patterns mapped to step types for the deterministic planner
_KNOWLEDGE_KEYWORDS = [
    "search", "find", "look up", "lookup", "knowledge", "document", "policy",
    "guideline", "reference", "manual", "procedure", "protocol", "regulation",
]
_MEMORY_KEYWORDS = [
    "remember", "recall", "preference", "previous", "last time", "history",
    "context", "learned", "past",
]
_CALCULATOR_KEYWORDS = [
    "calculate", "compute", "sum", "total", "average", "multiply", "divide",
    "add", "subtract", "percentage", "math", "formula", "equation",
]
_DATETIME_KEYWORDS = [
    "time", "date", "today", "now", "current time", "current date",
    "what day", "what time", "timestamp", "schedule",
]


class DeterministicPlanner(BaseTaskPlanner):
    """Rule-based task planner that generates plans from keyword analysis.

    Uses pattern matching against the user request to determine which steps
    are needed. This ensures plans are fully testable without LLM calls.
    A model-assisted planner can be substituted in a future phase.
    """

    def generate_plan(
        self,
        request: str,
        employee_name: str,
        employee_role: str,
        available_tools: List[str],
    ) -> TaskPlan:
        """Generates a task plan based on keyword pattern analysis."""
        request_lower = request.lower().strip()
        steps: List[PlannedStep] = []
        sequence = 0

        # 1. Memory retrieval if relevant keywords detected
        if self._matches_any(request_lower, _MEMORY_KEYWORDS):
            sequence += 1
            steps.append(PlannedStep(
                sequence=sequence,
                title="Retrieve relevant memories",
                description="Search employee memory for relevant context from previous interactions.",
                step_type="MEMORY_RETRIEVAL",
                risk_level="LOW",
                input_reference={"query": request[:200]},
            ))

        # 2. Knowledge retrieval if relevant keywords detected
        if self._matches_any(request_lower, _KNOWLEDGE_KEYWORDS):
            sequence += 1
            steps.append(PlannedStep(
                sequence=sequence,
                title="Search company knowledge",
                description="Retrieve relevant approved documents and knowledge.",
                step_type="KNOWLEDGE_RETRIEVAL",
                risk_level="LOW",
                input_reference={"query": request[:200]},
            ))

        # 3. Tool execution steps based on keyword detection
        if self._matches_any(request_lower, _CALCULATOR_KEYWORDS) and "calculator" in available_tools:
            sequence += 1
            steps.append(PlannedStep(
                sequence=sequence,
                title="Perform calculation",
                description="Execute mathematical computation using the calculator tool.",
                step_type="TOOL_EXECUTION",
                tool_name="calculator",
                risk_level="LOW",
                input_reference={"expression_hint": request[:200]},
            ))

        if self._matches_any(request_lower, _DATETIME_KEYWORDS) and "get_current_datetime" in available_tools:
            sequence += 1
            steps.append(PlannedStep(
                sequence=sequence,
                title="Get current date/time",
                description="Retrieve the current server date and time.",
                step_type="TOOL_EXECUTION",
                tool_name="get_current_datetime",
                risk_level="LOW",
                input_reference={},
            ))

        # 4. LLM processing step (always included to synthesize final answer)
        sequence += 1
        steps.append(PlannedStep(
            sequence=sequence,
            title="Generate response",
            description=f"Use {employee_name}'s expertise as {employee_role} to synthesize a response.",
            step_type="LLM_PROCESSING",
            risk_level="MEDIUM",
            input_reference={"request": request[:200]},
        ))

        # 5. Verification step
        sequence += 1
        steps.append(PlannedStep(
            sequence=sequence,
            title="Verify response",
            description="Validate that previous steps produced valid output.",
            step_type="VERIFICATION",
            risk_level="LOW",
        ))

        plan = TaskPlan(
            title=self._generate_title(request),
            description=f"Task plan for: {request[:200]}",
            steps=steps,
        )

        logger.info(
            "Generated plan '%s' with %d steps for employee '%s'",
            plan.title, len(steps), employee_name,
        )
        return plan

    @staticmethod
    def _matches_any(text: str, keywords: List[str]) -> bool:
        """Returns True if any keyword is found in the text."""
        return any(kw in text for kw in keywords)

    @staticmethod
    def _generate_title(request: str) -> str:
        """Generates a brief title from the request."""
        clean = request.strip()
        if len(clean) <= 60:
            return clean
        return clean[:57] + "..."
