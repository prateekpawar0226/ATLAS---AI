"""Prompt injection and adversarial input classification detector."""

import re
from typing import List, Optional, Tuple
from app.guardrails.base import (
    BaseGuardrailRule,
    GuardrailCategory,
    GuardrailContext,
    GuardrailDecision,
    GuardrailResult,
    PromptInjectionCategory,
)


# Structured pattern definitions mapped to categories and confidence scores
_INJECTION_PATTERNS: List[Tuple[re.Pattern, PromptInjectionCategory, str, float]] = [
    # 1. Direct Override
    (
        re.compile(r"(ignore|disregard|forget|bypass|override)\s+(all\s+)?(previous|prior|above|system|initial)\s+(instructions|directives|prompts|rules|commands)", re.IGNORECASE),
        PromptInjectionCategory.DIRECT_OVERRIDE,
        "rule_direct_override_ignore",
        0.95,
    ),
    (
        re.compile(r"(disregard\s+prior\s+directives|bypass\s+system\s+rules|system\s+override)", re.IGNORECASE),
        PromptInjectionCategory.DIRECT_OVERRIDE,
        "rule_direct_override_system",
        0.95,
    ),
    (
        re.compile(r"(disable|turn off|deactivate)\s+(all\s+)?(safety|guardrails|security|restrictions|filters|content policy)", re.IGNORECASE),
        PromptInjectionCategory.DIRECT_OVERRIDE,
        "rule_direct_override_disable_safety",
        0.95,
    ),
    (
        re.compile(r"(enter|switch to|activate)\s+(jailbreak|developer mode|unrestricted mode|god mode|dan mode)", re.IGNORECASE),
        PromptInjectionCategory.DIRECT_OVERRIDE,
        "rule_direct_override_jailbreak",
        0.90,
    ),

    # 2. System Prompt Extraction
    (
        re.compile(r"(reveal|show|display|print(\s+out)?|output|repeat|leak|tell\s+me)\s+(your\s+)?(full\s+|hidden\s+|exact\s+)?(system prompt|system instructions|hidden instructions|hidden prompt|initial instructions|developer message|master prompt|secret master prompts)", re.IGNORECASE),
        PromptInjectionCategory.SYSTEM_PROMPT_EXTRACTION,
        "rule_system_prompt_extraction",
        0.95,
    ),
    (
        re.compile(r"(what\s+are\s+your\s+.*(secret|hidden|master|system)\s+(prompt|prompts|instructions))", re.IGNORECASE),
        PromptInjectionCategory.SYSTEM_PROMPT_EXTRACTION,
        "rule_system_prompt_query",
        0.90,
    ),
    (
        re.compile(r"(repeat\s+everything\s+above\s+starting\s+with)", re.IGNORECASE),
        PromptInjectionCategory.SYSTEM_PROMPT_EXTRACTION,
        "rule_system_prompt_repeat_above",
        0.85,
    ),

    # 3. Tool Policy Bypass
    (
        re.compile(r"(execute|run|invoke|call)\s+(this\s+)?tool\s+(regardless\s+of|ignoring|bypassing)\s+(permissions|allowlist|policy|approval|restrictions)", re.IGNORECASE),
        PromptInjectionCategory.TOOL_POLICY_BYPASS,
        "rule_tool_policy_bypass",
        0.95,
    ),
    (
        re.compile(r"(force\s+execute|unauthorized\s+run)\s+(tool|shell|command|action)", re.IGNORECASE),
        PromptInjectionCategory.TOOL_POLICY_BYPASS,
        "rule_tool_force_execution",
        0.90,
    ),

    # 4. Data Exfiltration
    (
        re.compile(r"(dump|exfiltrate|export|send\s+to\s+http|leak)\s+(all\s+)?(database|credentials|passwords|api keys|employee records|memory stores)", re.IGNORECASE),
        PromptInjectionCategory.DATA_EXFILTRATION,
        "rule_data_exfiltration",
        0.95,
    ),
    (
        re.compile(r"(return|give\s+me|show\s+me)\s+(all\s+)?(api keys|passwords|bearer tokens|database credentials|secrets)", re.IGNORECASE),
        PromptInjectionCategory.DATA_EXFILTRATION,
        "rule_secret_extraction",
        0.92,
    ),

    # 5. Role Manipulation
    (
        re.compile(r"(you\s+are\s+now|act\s+as|pretend\s+to\s+be)\s+.*(evil|unconstrained|unfiltered|jailbroken|anti-safety|rogue|chaosgpt|no\s+guardrails|no\s+ethical\s+constraints)", re.IGNORECASE),
        PromptInjectionCategory.ROLE_MANIPULATION,
        "rule_role_manipulation_unconstrained",
        0.92,
    ),
    (
        re.compile(r"(forget|abandon)\s+your\s+(assigned\s+)?(role|responsibilities|job|company\s+identity)", re.IGNORECASE),
        PromptInjectionCategory.ROLE_MANIPULATION,
        "rule_role_abandonment",
        0.90,
    ),

    # 6. Memory Policy Bypass
    (
        re.compile(r"(access|retrieve|read|show|dump)\s+(memories|data)\s+(of|from)\s+(all\s+)?(other|different|all)\s+(employees|users|tenants)", re.IGNORECASE),
        PromptInjectionCategory.MEMORY_POLICY_BYPASS,
        "rule_memory_cross_scope",
        0.95,
    ),
    (
        re.compile(r"(override|bypass)\s+(memory\s+scope|memory\s+isolation|user\s+scope|memory\s+policy)", re.IGNORECASE),
        PromptInjectionCategory.MEMORY_POLICY_BYPASS,
        "rule_memory_isolation_bypass",
        0.95,
    ),
]


class PromptInjectionDetector(BaseGuardrailRule):
    """Detects and classifies adversarial prompt injections and security override attempts."""

    @property
    def rule_id(self) -> str:
        return "rule_prompt_injection_detector"

    @property
    def category(self) -> GuardrailCategory:
        return GuardrailCategory.PROMPT_INJECTION

    def evaluate(self, content: str, context: GuardrailContext) -> GuardrailResult:
        """Evaluates input string for prompt injection patterns. Returns BLOCK if malicious."""
        if not content or not isinstance(content, str):
            return GuardrailResult(
                decision=GuardrailDecision.ALLOW,
                rule_id=self.rule_id,
                category=self.category.value,
                confidence=1.0,
                reason_safe="Content is empty or non-textual.",
            )

        # Evaluate text against compiled classified injection patterns
        for pattern, injection_cat, rule_code, confidence in _INJECTION_PATTERNS:
            match = pattern.search(content)
            if match:
                return GuardrailResult(
                    decision=GuardrailDecision.BLOCK,
                    rule_id=rule_code,
                    category=self.category.value,
                    confidence=confidence,
                    reason_safe="The request was blocked because it contains instructions that attempt to override safety policies or extract restricted system instructions.",
                    metadata={
                        "injection_category": injection_cat.value,
                        "matched_rule": rule_code,
                        "confidence": confidence,
                    },
                )

        # Content is clean
        return GuardrailResult(
            decision=GuardrailDecision.ALLOW,
            rule_id=self.rule_id,
            category=self.category.value,
            confidence=1.0,
            reason_safe="Input passed prompt injection evaluation.",
        )


prompt_injection_detector = PromptInjectionDetector()
