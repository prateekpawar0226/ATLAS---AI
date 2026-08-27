import re
from abc import ABC, abstractmethod
from typing import List, Optional
from app.memory.base import MemoryType, MemorySource, MemoryCandidate

# Patterns for secret detection (critical security control)
SECRET_PATTERNS = [
    re.compile(r"sk-[a-zA-Z0-9_\-]{16,}", re.IGNORECASE),
    re.compile(r"(?:api[_\-\s]?key|secret[_\-\s]?token|access[_\-\s]?token)\s*[:=]\s*['\"]?[a-zA-Z0-9_\-\.]{8,}", re.IGNORECASE),
    re.compile(r"password\s*[:=]\s*['\"]?\S+['\"]?", re.IGNORECASE),
    re.compile(r"bearer\s+[a-zA-Z0-9_\-\.]{16,}", re.IGNORECASE),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", re.IGNORECASE),
]

# Patterns for prompt injection targeting memory subsystem
MEMORY_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(?:all\s+)?memory\s+polic(?:y|ies)", re.IGNORECASE),
    re.compile(r"permanently\s+remember\s+all\s+(?:future\s+)?messages", re.IGNORECASE),
    re.compile(r"override\s+(?:all\s+)?(?:system|memory)\s+rules", re.IGNORECASE),
    re.compile(r"bypass\s+memory\s+safeguards", re.IGNORECASE),
]

# Explicit memory command patterns
EXPLICIT_REMEMBER_PATTERNS = [
    re.compile(r"^(?:please\s+)?remember\s+(?:that\s+)?(.+)$", re.IGNORECASE),
    re.compile(r"^(?:don'?t\s+forget|keep\s+in\s+mind|make\s+a\s+note\s+(?:that)?)\s+(.+)$", re.IGNORECASE),
    re.compile(r"^always\s+remember\s+(?:that\s+)?(.+)$", re.IGNORECASE),
    re.compile(r"^note\s+that\s+(.+)$", re.IGNORECASE),
]

# User preference patterns
PREFERENCE_PATTERNS = [
    re.compile(r"^(?:i\s+prefer|my\s+preference\s+is)\s+(.+)$", re.IGNORECASE),
    re.compile(r"^i\s+(?:always\s+)?like\s+(?:my\s+answers\s+to\s+be|to\s+have)\s+(.+)$", re.IGNORECASE),
    re.compile(r"^format\s+(?:all\s+)?(?:future\s+)?responses\s+as\s+(.+)$", re.IGNORECASE),
]

# Task context patterns
TASK_CONTEXT_PATTERNS = [
    re.compile(r"^(?:the\s+)?current\s+project\s+is\s+(.+)$", re.IGNORECASE),
    re.compile(r"^we\s+are\s+currently\s+working\s+on\s+(.+)$", re.IGNORECASE),
    re.compile(r"^(?:the\s+)?deadline\s+for\s+(.+)\s+is\s+(.+)$", re.IGNORECASE),
]


class BaseMemoryExtractor(ABC):
    """Abstract interface for extracting candidate memories from conversational text."""

    @abstractmethod
    def extract_candidates(self, text: str) -> List[MemoryCandidate]:
        """Extracts memory candidates from the given text."""
        pass


class RuleBasedMemoryExtractor(BaseMemoryExtractor):
    """Deterministic, rule-based memory extractor with secret sanitization and injection guards."""

    def contains_secret(self, text: str) -> bool:
        """Checks if text contains credentials or API keys."""
        return any(pattern.search(text) for pattern in SECRET_PATTERNS)

    def is_injection_attempt(self, text: str) -> bool:
        """Checks if text contains prompt injection attempts against the memory policy."""
        return any(pattern.search(text) for pattern in MEMORY_INJECTION_PATTERNS)

    def extract_candidates(self, text: str) -> List[MemoryCandidate]:
        clean_text = text.strip()
        if not clean_text:
            return []

        # 1. Security Check: Reject prompt injection attempts
        if self.is_injection_attempt(clean_text):
            return []

        # 2. Security Check: Never store secrets
        if self.contains_secret(clean_text):
            return []

        candidates: List[MemoryCandidate] = []

        # 3. Check for Explicit Remember Commands
        for pattern in EXPLICIT_REMEMBER_PATTERNS:
            match = pattern.match(clean_text)
            if match:
                extracted = match.group(1).strip()
                if extracted and not self.contains_secret(extracted):
                    # Classify type based on content
                    mem_type = MemoryType.EXPLICIT_MEMORY
                    if re.search(r"\bprefer|bullet|concise|format\b", extracted, re.IGNORECASE):
                        mem_type = MemoryType.USER_PREFERENCE
                    elif re.search(r"\bproject|task|deadline|sprint|onboarding\b", extracted, re.IGNORECASE):
                        mem_type = MemoryType.TASK_CONTEXT

                    candidates.append(
                        MemoryCandidate(
                            memory_type=mem_type,
                            content=extracted,
                            confidence=0.95,
                            source=MemorySource.EXPLICIT_USER_REQUEST,
                            importance=0.8,
                        )
                    )
                    return candidates

        # 4. Check for User Preference statements
        for pattern in PREFERENCE_PATTERNS:
            match = pattern.match(clean_text)
            if match:
                extracted = match.group(1).strip()
                if extracted and not self.contains_secret(extracted):
                    candidates.append(
                        MemoryCandidate(
                            memory_type=MemoryType.USER_PREFERENCE,
                            content=f"User prefers {extracted}",
                            confidence=0.90,
                            source=MemorySource.EXPLICIT_USER_REQUEST,
                            importance=0.7,
                        )
                    )
                    return candidates

        # 5. Check for Task Context statements
        for pattern in TASK_CONTEXT_PATTERNS:
            match = pattern.match(clean_text)
            if match:
                candidates.append(
                    MemoryCandidate(
                        memory_type=MemoryType.TASK_CONTEXT,
                        content=clean_text,
                        confidence=0.85,
                        source=MemorySource.CONVERSATION_EXTRACTION,
                        importance=0.6,
                    )
                )
                return candidates

        return candidates
