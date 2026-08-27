"""OpenAI-compatible LLM Provider Adapter with structured error mapping."""

import json
import uuid
from typing import Any, Dict, List, Optional
import httpx
from app.gateway.base import (
    BaseAIProvider,
    AIResponse,
    ToolCallRequest,
    AIGatewayError,
    AIProviderUnavailableError,
    AIProviderTimeoutError,
    AIProviderRateLimitedError,
    AIProviderAuthError,
    AIProviderInvalidRequestError,
    AIProviderResponseError,
)
from app.core.logging import logger


class OpenAICompatibleProvider(BaseAIProvider):
    """OpenAI-compatible LLM Provider Adapter.
    Works seamlessly with OpenAI, Groq, Gemini OpenAI endpoints, Ollama, vLLM, etc.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4o-mini",
        api_base: str = "https://api.openai.com/v1",
        timeout_seconds: float = 30.0,
    ):
        self.api_key = api_key
        self.model = model
        self.api_base = api_base.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def generate_response(
        self,
        system_instruction: str,
        conversation_messages: List[Dict[str, Any]],
        tools: Optional[List[Dict[str, Any]]] = None,
    ) -> AIResponse:
        """Sends the contextual prompt frame and tools to the model provider."""
        if not self.api_key:
            raise AIProviderAuthError(
                "AI provider API key is not configured. Please set AI_API_KEY in your environment."
            )

        url = f"{self.api_base}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        # Build payload with system prompt first, followed by message history
        messages_payload: List[Dict[str, Any]] = [
            {"role": "system", "content": system_instruction}
        ]
        for msg in conversation_messages:
            messages_payload.append(msg)

        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": messages_payload,
            "temperature": 0.4,
        }

        if tools and len(tools) > 0:
            payload["tools"] = tools
            payload["tool_choice"] = "auto"

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(url, json=payload, headers=headers)

            if response.status_code != 200:
                logger.error(
                    "AI Provider returned error status %d: %s",
                    response.status_code,
                    response.text[:200],
                )
                if response.status_code in (401, 403):
                    raise AIProviderAuthError(f"AI provider authentication failed with HTTP {response.status_code}.")
                elif response.status_code in (400, 422):
                    raise AIProviderInvalidRequestError(f"AI provider rejected request with HTTP {response.status_code}.")
                elif response.status_code == 429:
                    raise AIProviderRateLimitedError("AI provider rate limit reached (HTTP 429).")
                elif response.status_code == 504:
                    raise AIProviderTimeoutError("AI provider gateway timed out (HTTP 504).")
                else:
                    raise AIProviderUnavailableError(f"AI provider returned HTTP error {response.status_code}.")

            data = response.json()
            choices = data.get("choices")
            if not choices or not isinstance(choices, list) or len(choices) == 0:
                raise AIProviderResponseError("AI provider returned empty choices list.")

            first_choice = choices[0]
            message_obj = first_choice.get("message", {})
            content = message_obj.get("content")
            raw_tool_calls = message_obj.get("tool_calls", [])

            parsed_tool_calls: List[ToolCallRequest] = []
            if raw_tool_calls and isinstance(raw_tool_calls, list):
                for tc in raw_tool_calls:
                    func = tc.get("function", {})
                    fn_name = func.get("name", "")
                    fn_args_raw = func.get("arguments", "{}")
                    try:
                        if isinstance(fn_args_raw, str):
                            fn_args = json.loads(fn_args_raw)
                        elif isinstance(fn_args_raw, dict):
                            fn_args = fn_args_raw
                        else:
                            fn_args = {}
                    except Exception:
                        fn_args = {}

                    parsed_tool_calls.append(
                        ToolCallRequest(
                            id=tc.get("id") or str(uuid.uuid4()),
                            name=fn_name,
                            arguments=fn_args,
                        )
                    )

            if content is None and not parsed_tool_calls:
                raise AIProviderResponseError("AI provider returned message with no content and no tool calls.")

            return AIResponse(
                content=content.strip() if isinstance(content, str) else None,
                tool_calls=parsed_tool_calls,
            )

        except httpx.TimeoutException as exc:
            logger.warning("AI provider request timed out after %.1fs: %s", self.timeout_seconds, exc)
            raise AIProviderTimeoutError(f"AI provider request timed out after {self.timeout_seconds} seconds.") from exc
        except httpx.RequestError as exc:
            logger.error("Failed to reach AI provider: %s", exc)
            raise AIProviderUnavailableError(f"Could not connect to AI provider at {self.api_base}.") from exc
        except AIGatewayError:
            raise
        except Exception as exc:
            logger.error("Unexpected error during AI generation: %s", exc)
            raise AIProviderUnavailableError("An unexpected error occurred while contacting the AI provider.") from exc
