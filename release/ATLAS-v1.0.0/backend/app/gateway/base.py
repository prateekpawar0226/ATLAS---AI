"""Base abstractions, exceptions, and failure classifications for AI Gateway."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


class AIErrorCategory(str, Enum):
    """Categorization of AI provider failures to guide retry and circuit-breaking decisions."""
    TRANSIENT = "TRANSIENT"
    RATE_LIMITED = "RATE_LIMITED"
    AUTHENTICATION = "AUTHENTICATION"
    INVALID_REQUEST = "INVALID_REQUEST"
    PROVIDER_UNAVAILABLE = "PROVIDER_UNAVAILABLE"
    TIMEOUT = "TIMEOUT"
    UNKNOWN = "UNKNOWN"


class CircuitState(str, Enum):
    """Operational states for AI Gateway Circuit Breaker."""
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


class AIGatewayError(Exception):
    """Base exception for AI Gateway errors."""

    def __init__(
        self,
        message: str,
        status_code: int = 502,
        category: AIErrorCategory = AIErrorCategory.UNKNOWN,
        is_retryable: bool = False,
    ):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.category = category
        self.is_retryable = is_retryable


class AIProviderUnavailableError(AIGatewayError):
    """Raised when the AI provider cannot be reached or returns 5xx."""

    def __init__(self, message: str = "AI model provider is currently unavailable."):
        super().__init__(
            message=message,
            status_code=502,
            category=AIErrorCategory.PROVIDER_UNAVAILABLE,
            is_retryable=True,
        )


class AIProviderTimeoutError(AIProviderUnavailableError):
    """Raised when the AI provider request exceeds timeout limit."""

    def __init__(self, message: str = "AI model provider request timed out."):
        super().__init__(message=message)
        self.status_code = 504
        self.category = AIErrorCategory.TIMEOUT
        self.is_retryable = True


class AIProviderRateLimitedError(AIProviderUnavailableError):
    """Raised when the AI provider returns a 429 Rate Limit."""

    def __init__(self, message: str = "AI model provider rate limit reached. Backing off."):
        super().__init__(message=message)
        self.status_code = 429
        self.category = AIErrorCategory.RATE_LIMITED
        self.is_retryable = True


class AIProviderAuthError(AIProviderUnavailableError):
    """Raised when the API key or authentication fails (non-retryable)."""

    def __init__(self, message: str = "AI model provider authentication failed."):
        super().__init__(message=message)
        self.status_code = 401
        self.category = AIErrorCategory.AUTHENTICATION
        self.is_retryable = False


class AIProviderInvalidRequestError(AIProviderUnavailableError):
    """Raised when the prompt or payload is rejected as invalid (non-retryable)."""

    def __init__(self, message: str = "AI model request was malformed or invalid."):
        super().__init__(message=message)
        self.status_code = 400
        self.category = AIErrorCategory.INVALID_REQUEST
        self.is_retryable = False


class AIProviderResponseError(AIGatewayError):
    """Raised when provider returns an unexpected or unparseable payload."""

    def __init__(self, message: str = "Received invalid response format from AI provider."):
        super().__init__(
            message=message,
            status_code=502,
            category=AIErrorCategory.PROVIDER_UNAVAILABLE,
            is_retryable=True,
        )


class AICircuitBreakerOpenError(AIGatewayError):
    """Raised when circuit breaker is open to fail fast and protect system stability."""

    def __init__(self, message: str = "AI Gateway circuit breaker is OPEN. Upstream provider is degraded."):
        super().__init__(
            message=message,
            status_code=503,
            category=AIErrorCategory.PROVIDER_UNAVAILABLE,
            is_retryable=False,
        )


@dataclass
class ToolCallRequest:
    """Represents a tool execution request initiated by the AI model."""
    id: str
    name: str
    arguments: Dict[str, Any]


@dataclass
class AIResponse:
    """Encapsulates the response from the AI provider, which can be text and/or tool calls."""
    content: Optional[str] = None
    tool_calls: List[ToolCallRequest] = field(default_factory=list)

    def __str__(self) -> str:
        return self.content or ""


class BaseAIProvider(ABC):
    """Abstract interface for AI model providers."""

    @abstractmethod
    def generate_response(
        self,
        system_instruction: str,
        conversation_messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
    ) -> AIResponse:
        """Generates a response from the LLM provider."""
        pass
