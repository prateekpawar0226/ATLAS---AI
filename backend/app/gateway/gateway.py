"""Central AI Gateway with Circuit Breaker, Multi-Key Pool Failover, Bounded Retries, and Reliability Protection."""

import random
import time
from typing import Any, Dict, List, Optional
from app.core.config import settings
from app.gateway.base import (
    BaseAIProvider,
    AIResponse,
    AIErrorCategory,
    CircuitState,
    AIGatewayError,
    AICircuitBreakerOpenError,
    AIProviderUnavailableError,
    AIProviderRateLimitedError,
)
from app.gateway.openai_provider import OpenAICompatibleProvider
from app.gateway.key_pool import key_pool_manager, KeyEntry
from app.observability.metrics import metrics_collector
from app.observability.cost import cost_collector
from app.observability.correlation import get_current_tenant_id
from app.core.logging import logger


class CircuitBreaker:
    """Protects system stability by fast-failing requests when upstream AI provider is degraded."""

    def __init__(
        self,
        failure_threshold: int = 5,
        cooldown_seconds: float = 30.0,
    ):
        self.failure_threshold = failure_threshold
        self.cooldown_seconds = cooldown_seconds
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = 0.0

    def before_call(self) -> None:
        """Evaluates circuit state before dispatching call."""
        now = time.time()
        if self.state == CircuitState.OPEN:
            if now - self.last_failure_time >= self.cooldown_seconds:
                logger.info("AI Gateway Circuit Breaker transitioning from OPEN to HALF_OPEN (probe allowed).")
                self.state = CircuitState.HALF_OPEN
            else:
                raise AICircuitBreakerOpenError()

    def record_success(self) -> None:
        """Resets failure counts on successful operation."""
        if self.state in (CircuitState.HALF_OPEN, CircuitState.OPEN):
            logger.info("AI Gateway Circuit Breaker transitioning to CLOSED after successful probe.")
        self.state = CircuitState.CLOSED
        self.failure_count = 0

    def record_failure(self, is_retryable: bool = True) -> None:
        """Records error and opens circuit if threshold exceeded."""
        if not is_retryable:
            return  # Non-retryable errors (e.g. invalid request) do not indicate provider degradation

        self.failure_count += 1
        self.last_failure_time = time.time()

        if self.failure_count >= self.failure_threshold or self.state == CircuitState.HALF_OPEN:
            if self.state != CircuitState.OPEN:
                logger.warning(
                    "AI Gateway Circuit Breaker OPENED after %d consecutive failures.",
                    self.failure_count,
                )
            self.state = CircuitState.OPEN

    def reset(self) -> None:
        """Resets circuit breaker for testing."""
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time = 0.0


class AIGateway:
    """Central AI Gateway managing multi-key pool failover, circuit breaker, retries, and telemetry."""

    def __init__(
        self,
        provider: Optional[BaseAIProvider] = None,
        max_retries: int = 2,
        circuit_breaker: Optional[CircuitBreaker] = None,
    ):
        self.provider = provider if provider is not None else self._initialize_default_provider()
        self.max_retries = max_retries
        self.circuit_breaker = circuit_breaker or CircuitBreaker()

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
        employee_id: Optional[str] = None,
    ) -> AIResponse:
        """Dispatches prompt frames to provider with multi-key failover, circuit breaker, and retries."""
        # 1. Check circuit breaker state before starting request
        self.circuit_breaker.before_call()

        # Get candidate keys from pool for failover support
        candidate_keys = key_pool_manager.get_candidate_keys()
        
        # If no pool keys exist, attempt with default provider
        key_attempts = candidate_keys if candidate_keys else [None]
        last_exception: Optional[Exception] = None

        for key_entry in key_attempts:
            # If candidate key available, swap active key dynamically for rotation
            if key_entry and hasattr(self.provider, "api_key"):
                self.provider.api_key = key_entry.raw_key

            attempt = 0
            while attempt <= self.max_retries:
                attempt += 1
                start_time = time.perf_counter()

                try:
                    response = self.provider.generate_response(
                        system_instruction=system_instruction,
                        conversation_messages=conversation_messages,
                        tools=tools,
                    )
                    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

                    # Success: Record key success & circuit breaker reset
                    if key_entry:
                        key_pool_manager.mark_key_success(key_entry.key_id)
                    self.circuit_breaker.record_success()
                    metrics_collector.record_ai_request(duration_ms, error=False)

                    # Track cost telemetry
                    tenant_id = get_current_tenant_id() or "system"
                    prompt_content = system_instruction + "".join(str(m.get("content", "")) for m in conversation_messages)
                    completion_content = response.content or ""
                    cost_collector.record_ai_usage(
                        organization_id=tenant_id,
                        prompt_text=prompt_content,
                        completion_text=completion_content,
                        employee_id=employee_id,
                    )

                    return response

                except AIProviderRateLimitedError as exc:
                    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
                    metrics_collector.record_ai_request(duration_ms, error=True)
                    last_exception = exc

                    # Mark current key as exhausted/cooldown and break to try NEXT candidate key in pool
                    if key_entry:
                        key_pool_manager.mark_key_exhausted(key_entry.key_id, str(exc))
                        logger.warning(
                            f"Key {key_entry.masked_key} rate limited (429). Triggering automatic failover to next pool key..."
                        )
                        break  # Break retry loop to switch to next key in key_attempts
                    
                    if attempt > self.max_retries:
                        self.circuit_breaker.record_failure(is_retryable=True)
                        raise exc

                    delay = (0.05 * (2 ** (attempt - 1))) + random.uniform(0.01, 0.03)
                    time.sleep(delay)

                except AIGatewayError as exc:
                    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
                    metrics_collector.record_ai_request(duration_ms, error=True)
                    last_exception = exc

                    # Do not retry non-retryable errors or if retries exhausted
                    if not exc.is_retryable or attempt > self.max_retries:
                        self.circuit_breaker.record_failure(is_retryable=exc.is_retryable)
                        raise exc

                    # Exponential backoff with jitter
                    delay = (0.05 * (2 ** (attempt - 1))) + random.uniform(0.01, 0.03)
                    logger.warning(
                        "AI Gateway attempt %d/%d failed with %s (%s). Retrying in %.2fs...",
                        attempt,
                        self.max_retries + 1,
                        exc.__class__.__name__,
                        exc.message,
                        delay,
                    )
                    time.sleep(delay)

                except Exception as exc:
                    duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
                    metrics_collector.record_ai_request(duration_ms, error=True)
                    self.circuit_breaker.record_failure(is_retryable=True)
                    last_exception = exc

                    if attempt > self.max_retries:
                        raise AIProviderUnavailableError(f"AI Gateway failed after {attempt} attempts: {str(exc)}")

                    delay = (0.1 * (2 ** (attempt - 1))) + random.uniform(0.01, 0.05)
                    logger.warning(
                        "AI Gateway unexpected error on attempt %d: %s. Retrying in %.2fs...",
                        attempt,
                        str(exc),
                        delay,
                    )
                    time.sleep(delay)

        if last_exception:
            raise last_exception
        raise AIProviderUnavailableError("AI Gateway request failed unexpectedly across all key pool candidates.")


# Global singleton instance
ai_gateway = AIGateway()


def get_ai_gateway() -> AIGateway:
    """FastAPI dependency for accessing the AI Gateway."""
    return ai_gateway
