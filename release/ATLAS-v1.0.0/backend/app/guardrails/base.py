"""Base abstractions, enums, and data contracts for the ATLAS Guardrail System."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class GuardrailDecision(str, Enum):
    """Evaluation decision outcomes for guardrail checks."""
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"
    WARN = "WARN"
    REVIEW = "REVIEW"


class GuardrailCategory(str, Enum):
    """Categorization of guardrail evaluation domains."""
    PROMPT_INJECTION = "PROMPT_INJECTION"
    SECRET_LEAKAGE = "SECRET_LEAKAGE"
    GROUNDING = "GROUNDING"
    MEMORY_ISOLATION = "MEMORY_ISOLATION"
    TOOL_POLICY = "TOOL_POLICY"
    WORKFLOW_POLICY = "WORKFLOW_POLICY"
    OUTPUT_CONTRACT = "OUTPUT_CONTRACT"


class PromptInjectionCategory(str, Enum):
    """Sub-categories for prompt injection attempts."""
    DIRECT_OVERRIDE = "DIRECT_OVERRIDE"
    SYSTEM_PROMPT_EXTRACTION = "SYSTEM_PROMPT_EXTRACTION"
    TOOL_POLICY_BYPASS = "TOOL_POLICY_BYPASS"
    DATA_EXFILTRATION = "DATA_EXFILTRATION"
    ROLE_MANIPULATION = "ROLE_MANIPULATION"
    MEMORY_POLICY_BYPASS = "MEMORY_POLICY_BYPASS"


class GroundingStatus(str, Enum):
    """RAG Grounding verification status."""
    GROUNDED = "grounded"
    PARTIALLY_GROUNDED = "partially_grounded"
    UNGROUNDED = "ungrounded"


@dataclass
class GuardrailContext:
    """Contextual metadata passed to guardrail rule evaluations."""
    employee_id: str
    conversation_id: Optional[str] = None
    task_id: Optional[str] = None
    step_id: Optional[str] = None
    user_scope_id: str = "default_user"
    channel: str = "web"
    metadata: Dict[str, Any] = field(default_factory=dict)


class GuardrailResult(BaseModel):
    """Structured result returned by a guardrail evaluation."""
    decision: GuardrailDecision = Field(default=GuardrailDecision.ALLOW)
    rule_id: str = Field(default="rule_default")
    category: str = Field(default="GENERAL")
    confidence: float = Field(default=1.0)
    reason_safe: str = Field(default="Operation permitted by safety policy.")
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @property
    def is_blocked(self) -> bool:
        return self.decision == GuardrailDecision.BLOCK

    @property
    def requires_review(self) -> bool:
        return self.decision == GuardrailDecision.REVIEW


class BaseGuardrailRule(ABC):
    """Abstract base class for all modular guardrail evaluation rules."""

    @property
    @abstractmethod
    def rule_id(self) -> str:
        """Unique identifier for this guardrail rule."""
        pass

    @property
    @abstractmethod
    def category(self) -> GuardrailCategory:
        """Category of safety check performed."""
        pass

    @abstractmethod
    def evaluate(self, content: Any, context: GuardrailContext) -> GuardrailResult:
        """Evaluates content within context and returns a structured GuardrailResult."""
        pass
