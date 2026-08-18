import pytest
from unittest.mock import MagicMock, patch
import httpx
from app.gateway.gateway import AIGateway
from app.gateway.openai_provider import OpenAICompatibleProvider
from app.gateway.base import (
    AIResponse,
    AIProviderUnavailableError,
    AIProviderTimeoutError,
    AIProviderResponseError,
)
from app.models.employee import Employee
from app.services.conversation_service import ConversationService


def test_ai_gateway_dispatch():
    """Verify AIGateway delegates generate_response to active provider."""
    mock_provider = MagicMock()
    mock_provider.generate_response.return_value = AIResponse(content="Mocked AI Response")

    gateway = AIGateway(provider=mock_provider)
    result = gateway.generate_response(
        system_instruction="You are a helper.",
        conversation_messages=[{"role": "user", "content": "Hi"}],
    )

    assert result.content == "Mocked AI Response"
    mock_provider.generate_response.assert_called_once_with(
        system_instruction="You are a helper.",
        conversation_messages=[{"role": "user", "content": "Hi"}],
        tools=None,
    )


def test_system_instruction_framing():
    """Verify ConversationService.build_system_instruction incorporates all required Phase 2 & 4 context."""
    emp = Employee(
        name="Atlas Security",
        role="Cybersecurity Analyst",
        responsibilities="Threat analysis and log auditing",
        system_instructions="Only give actionable defensive advice.",
        status="active",
    )

    prompt = ConversationService.build_system_instruction(emp)

    assert "Atlas Security" in prompt
    assert "Cybersecurity Analyst" in prompt
    assert "Threat analysis and log auditing" in prompt
    assert "Only give actionable defensive advice." in prompt
    assert "Behavioral Mandates" in prompt
    assert "stay within your assigned professional role" in prompt


def test_openai_provider_missing_api_key_raises_error():
    """Verify OpenAICompatibleProvider raises error if API key is unset."""
    provider = OpenAICompatibleProvider(api_key=None)
    with pytest.raises(AIProviderUnavailableError) as exc_info:
        provider.generate_response("System prompt", [{"role": "user", "content": "Hello"}])
    assert "API key is not configured" in str(exc_info.value)


@patch("httpx.Client.post")
def test_openai_provider_successful_call(mock_post):
    """Verify OpenAICompatibleProvider formats payload and extracts response text correctly."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [
            {
                "message": {
                    "role": "assistant",
                    "content": "Hello! I am ready to help.",
                }
            }
        ]
    }
    mock_post.return_value = mock_response

    provider = OpenAICompatibleProvider(
        api_key="test-key",
        model="gpt-4o-mini",
        api_base="https://api.openai.com/v1",
    )
    res = provider.generate_response("You are an assistant.", [{"role": "user", "content": "Hello"}])

    assert res.content == "Hello! I am ready to help."
    mock_post.assert_called_once()
    call_kwargs = mock_post.call_args[1]
    assert call_kwargs["json"]["model"] == "gpt-4o-mini"
    assert call_kwargs["json"]["messages"][0]["role"] == "system"
    assert call_kwargs["json"]["messages"][1]["role"] == "user"


@patch("httpx.Client.post")
def test_openai_provider_timeout_handling(mock_post):
    """Verify provider raises AIProviderTimeoutError on network timeout."""
    mock_post.side_effect = httpx.TimeoutException("Read timeout")

    provider = OpenAICompatibleProvider(api_key="test-key")
    with pytest.raises(AIProviderTimeoutError):
        provider.generate_response("System prompt", [{"role": "user", "content": "Hello"}])


@patch("httpx.Client.post")
def test_openai_provider_malformed_response_handling(mock_post):
    """Verify provider raises AIProviderResponseError on unexpected payload structure."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"choices": []}  # Empty choices
    mock_post.return_value = mock_response

    provider = OpenAICompatibleProvider(api_key="test-key")
    with pytest.raises(AIProviderResponseError):
        provider.generate_response("System prompt", [{"role": "user", "content": "Hello"}])
