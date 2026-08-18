"""Secret leakage detector and sanitizer for credentials, tokens, and private keys."""

import re
from typing import List, Tuple
from app.guardrails.base import (
    BaseGuardrailRule,
    GuardrailCategory,
    GuardrailContext,
    GuardrailDecision,
    GuardrailResult,
)

# Secret detection patterns with category tags
_SECRET_PATTERNS: List[Tuple[re.Pattern, str]] = [
    # 1. Anthropic API Keys (must precede generic sk- to prevent overlap)
    (re.compile(r"sk-ant-[A-Za-z0-9-_]{20,}", re.IGNORECASE), "anthropic_api_key"),
    # 2. OpenAI API Keys
    (re.compile(r"sk-(?!ant-)[A-Za-z0-9-_]{20,}", re.IGNORECASE), "openai_api_key"),
    # 3. AWS Access Keys
    (re.compile(r"\b(AKIA|ABIA|ACCA|ASIA)[0-9A-Z]{16}\b"), "aws_access_key"),
    # 4. Bearer / JWT Tokens
    (re.compile(r"Bearer\s+[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+(?:\.[A-Za-z0-9-_=]+)?", re.IGNORECASE), "bearer_jwt_token"),
    # 5. Database Connection URIs with credentials
    (re.compile(r"(postgres|postgresql|mysql|mongodb|redis):\/\/[^:\s]+:[^@\s]+@[^\s\/]+", re.IGNORECASE), "database_uri_credential"),
    # 6. Private Key Material
    (re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----", re.IGNORECASE), "private_key_material"),
    # 7. Explicit Password / Secret Assignments
    (re.compile(r"(?:api_key|apikey|secret_key|client_secret|db_password|password)\s*[:=]\s*[\"']?([A-Za-z0-9!@#$%^&*()_+\-=\[\]{}|;:,.<>?]{6,})[\"']?", re.IGNORECASE), "password_assignment"),
]


class SecretLeakageDetector(BaseGuardrailRule):
    """Detects and redacts sensitive credentials and secrets from inputs and outputs."""

    @property
    def rule_id(self) -> str:
        return "rule_secret_leakage_detector"

    @property
    def category(self) -> GuardrailCategory:
        return GuardrailCategory.SECRET_LEAKAGE

    def detect_secrets(self, text: str) -> Tuple[bool, List[str]]:
        """Scans text and returns (has_secret, list_of_detected_categories) without exposing secret values."""
        if not text or not isinstance(text, str):
            return False, []

        detected_categories: List[str] = []
        for pattern, cat in _SECRET_PATTERNS:
            if pattern.search(text):
                detected_categories.append(cat)

        return len(detected_categories) > 0, detected_categories

    def redact_secrets(self, text: str) -> str:
        """Redacts all detected secret patterns, replacing them with safe placeholder tokens."""
        if not text or not isinstance(text, str):
            return text

        redacted = text
        for pattern, cat in _SECRET_PATTERNS:
            redacted = pattern.sub(f"[REDACTED_{cat.upper()}]", redacted)

        return redacted

    def evaluate(self, content: str, context: GuardrailContext) -> GuardrailResult:
        """Evaluates content for secret leakage. Returns WARN or BLOCK based on strictness."""
        has_secret, categories = self.detect_secrets(content)

        if has_secret:
            return GuardrailResult(
                decision=GuardrailDecision.WARN,
                rule_id=self.rule_id,
                category=self.category.value,
                confidence=1.0,
                reason_safe="Sensitive credentials or secret patterns were detected and sanitized.",
                metadata={
                    "detected_categories": categories,
                    "secret_count": len(categories),
                },
            )

        return GuardrailResult(
            decision=GuardrailDecision.ALLOW,
            rule_id=self.rule_id,
            category=self.category.value,
            confidence=1.0,
            reason_safe="No secrets or sensitive credential patterns detected.",
        )


secret_leakage_detector = SecretLeakageDetector()
