"""Automated tests for AI Gateway Reliability, Circuit Breaker & Error Classification."""

import pytest
import time
from typing import Any, Dict, List
from app.gateway.base import (
    BaseAIProvider,
    AIResponse,
    CircuitState,
    AIErrorCategory,
    AIProviderUnavailableError,
    AIProviderAuthError,
    AIProviderInvalidRequestError,
    AICircuitBreakerOpenError,
)
from app.gateway.gateway import AIGateway, CircuitBreaker


class FlakyAIProvider(BaseAIProvider):
    """Fails N times with retryable error before succeeding."""

    def __init__(self, fail_count: int = 2):
        self.fail_count = fail_count
        self.attempts = 0

    def generate_response(self, system_instruction: str, conversation_messages: List[Dict[str, Any]], tools: Any = None) -> AIResponse:
        self.attempts += 1
        if self.attempts <= self.fail_count:
            raise AIProviderUnavailableError(f"Transient failure #{self.attempts}")
        return AIResponse(content=f"Success on attempt #{self.attempts}")


class PermanentErrorAIProvider(BaseAIProvider):
    """Throws non-retryable authentication error."""

    def __init__(self):
        self.attempts = 0

    def generate_response(self, system_instruction: str, conversation_messages: List[Dict[str, Any]], tools: Any = None) -> AIResponse:
        self.attempts += 1
        raise AIProviderAuthError("Invalid API key provided.")


def test_circuit_breaker_transitions():
    cb = CircuitBreaker(failure_threshold=3, cooldown_seconds=0.1)
    assert cb.state == CircuitState.CLOSED

    # Record 2 failures -> stays CLOSED
    cb.record_failure(is_retryable=True)
    cb.record_failure(is_retryable=True)
    assert cb.state == CircuitState.CLOSED

    # 3rd failure -> trips to OPEN
    cb.record_failure(is_retryable=True)
    assert cb.state == CircuitState.OPEN

    # In OPEN state, before_call raises AICircuitBreakerOpenError
    with pytest.raises(AICircuitBreakerOpenError):
        cb.before_call()

    # Wait for cooldown
    time.sleep(0.12)

    # Calling before_call transitions to HALF_OPEN (probe allowed)
    cb.before_call()
    assert cb.state == CircuitState.HALF_OPEN

    # Record success -> resets to CLOSED
    cb.record_success()
    assert cb.state == CircuitState.CLOSED
    assert cb.failure_count == 0


def test_ai_gateway_bounded_retries_recovers():
    provider = FlakyAIProvider(fail_count=2)
    cb = CircuitBreaker(failure_threshold=5)
    gateway = AIGateway(provider=provider, max_retries=2, circuit_breaker=cb)

    # Fails 2 times, succeeds on 3rd attempt within max_retries=2
    response = gateway.generate_response(
        system_instruction="System prompt",
        conversation_messages=[{"role": "user", "content": "Hello"}],
    )

    assert response.content == "Success on attempt #3"
    assert provider.attempts == 3


def test_ai_gateway_non_retryable_auth_error_fails_immediately():
    provider = PermanentErrorAIProvider()
    cb = CircuitBreaker(failure_threshold=5)
    gateway = AIGateway(provider=provider, max_retries=3, circuit_breaker=cb)

    with pytest.raises(AIProviderAuthError):
        gateway.generate_response(
            system_instruction="System prompt",
            conversation_messages=[{"role": "user", "content": "Hello"}],
        )

    # Must NOT retry auth failures (attempts must remain exactly 1)
    assert provider.attempts == 1
