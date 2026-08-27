"""ATLAS Observability, Metrics, Tracing, and Correlation Package."""

from app.observability.logging import logger, setup_structured_logging, redact_sensitive_text
from app.observability.metrics import (
    metrics_collector,
    Counter,
    Gauge,
    Histogram,
    calculate_percentile,
    aggregate_latency_statistics,
)
from app.observability.tracing import tracer, Span, Tracer
from app.observability.correlation import (
    get_correlation_id,
    set_correlation_id,
    get_current_tenant_id,
    set_current_tenant_id,
    get_current_user_id,
    set_current_user_id,
)
from app.observability.health import SystemHealthInspector
from app.observability.cost import cost_collector
from app.observability.middleware import ObservabilityMiddleware

__all__ = [
    "logger",
    "setup_structured_logging",
    "redact_sensitive_text",
    "metrics_collector",
    "Counter",
    "Gauge",
    "Histogram",
    "calculate_percentile",
    "aggregate_latency_statistics",
    "tracer",
    "Span",
    "Tracer",
    "get_correlation_id",
    "set_correlation_id",
    "get_current_tenant_id",
    "set_current_tenant_id",
    "get_current_user_id",
    "set_current_user_id",
    "SystemHealthInspector",
    "cost_collector",
    "ObservabilityMiddleware",
]
