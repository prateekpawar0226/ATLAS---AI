from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


class AIGatewayError(Exception):
    """Base exception for AI Gateway errors."""
    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class AIProviderUnavailableError(AIGatewayError):
    """Raised when the AI provider cannot be reached or returns a 5xx / connection failure."""
    def __init__(self, message: str = "AI model provider is currently unavailable."):
        super().__init__(message, status_code=502)


class AIProviderTimeoutError(AIGatewayError):
    """Raised when the AI provider request times out."""
    def __init__(self, message: str = "AI model provider request timed out."):
        super().__init__(message, status_code=504)


class AIProviderResponseError(AIGatewayError):
    """Raised when the provider returns an unexpected or unparseable payload."""
    def __init__(self, message: str = "Received invalid response format from AI provider."):
        super().__init__(message, status_code=502)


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
        """Generates a response from the LLM provider.
        
        Args:
            system_instruction: Formatted system prompt with employee persona & boundaries.
            conversation_messages: List of message dicts with 'role' ('user'/'assistant'/'tool') and 'content'.
            tools: Optional list of tool schemas in OpenAI format.
            
        Returns:
            AIResponse object containing text content and/or tool calls.
        """
        pass
