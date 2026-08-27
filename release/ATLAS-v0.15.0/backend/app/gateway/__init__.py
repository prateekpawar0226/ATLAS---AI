"""AI Gateway abstraction layer and provider adapters."""
from app.gateway.base import (
    BaseAIProvider,
    AIGatewayError,
    AIProviderUnavailableError,
    AIProviderTimeoutError,
    AIProviderResponseError,
)
from app.gateway.openai_provider import OpenAICompatibleProvider
from app.gateway.gateway import AIGateway, ai_gateway, get_ai_gateway

__all__ = [
    "BaseAIProvider",
    "AIGatewayError",
    "AIProviderUnavailableError",
    "AIProviderTimeoutError",
    "AIProviderResponseError",
    "OpenAICompatibleProvider",
    "AIGateway",
    "ai_gateway",
    "get_ai_gateway",
]
