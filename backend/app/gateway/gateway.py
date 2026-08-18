from typing import Any, Dict, List, Optional
from app.core.config import settings
from app.gateway.base import BaseAIProvider, AIResponse
from app.gateway.openai_provider import OpenAICompatibleProvider


class AIGateway:
    """Central AI Gateway managing LLM provider abstraction, tools, and context dispatch."""

    def __init__(self, provider: Optional[BaseAIProvider] = None):
        if provider is not None:
            self.provider = provider
        else:
            self.provider = self._initialize_default_provider()

    def _initialize_default_provider(self) -> BaseAIProvider:
        """Instantiates the default provider based on application configuration."""
        return OpenAICompatibleProvider(
            api_key=settings.AI_API_KEY,
            model=settings.AI_MODEL,
            api_base=settings.AI_API_BASE,
            timeout_seconds=settings.AI_TIMEOUT_SECONDS,
        )

    def set_provider(self, provider: BaseAIProvider) -> None:
        """Allows swapping the provider adapter dynamically (e.g. for mock testing)."""
        self.provider = provider

    def generate_response(
        self,
        system_instruction: str,
        conversation_messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
    ) -> AIResponse:
        """Dispatches prompt frames and tool definitions to the active model provider adapter."""
        return self.provider.generate_response(
            system_instruction=system_instruction,
            conversation_messages=conversation_messages,
            tools=tools,
        )


# Global singleton instance
ai_gateway = AIGateway()


def get_ai_gateway() -> AIGateway:
    """FastAPI dependency for accessing the AI Gateway."""
    return ai_gateway
