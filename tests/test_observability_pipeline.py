"""Automated tests for ATLAS Observability, Structured Logging, Metrics & Tracing."""

import json
import logging
import pytest
from app.observability.correlation import (
    get_correlation_id,
    set_correlation_id,
    get_current_tenant_id,
    set_current_tenant_id,
    get_current_user_id,
    set_current_user_id,
)
from app.observability.logging import (
    redact_sensitive_text,
    SensitiveDataFilter,
    JSONFormatter,
)
from app.observability.metrics import (
    MetricsCollector,
    Counter,
    Gauge,
    Histogram,
    calculate_percentile,
    aggregate_latency_statistics,
)
from app.observability.tracing import Tracer, Span
from app.observability.health import SystemHealthInspector
from app.core.config import settings


def test_secret_redaction_in_text():
    raw_text = "User bearer token is Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.do_not_leak_secret and openai key is sk-1234567890abcdef1234567890abcdef"
    redacted = redact_sensitive_text(raw_text)

    assert "Bearer [REDACTED]" in redacted
    assert "[REDACTED_OPENAI_KEY]" in redacted
    assert "eyJhbGci" not in redacted
    assert "sk-1234567890" not in redacted


def test_correlation_id_and_tenant_context():
    set_correlation_id("req_custom_12345")
    assert get_correlation_id() == "req_custom_12345"

    set_current_tenant_id("org_alpha_999")
    assert get_current_tenant_id() == "org_alpha_999"

    set_current_user_id("user_beta_777")
    assert get_current_user_id() == "user_beta_777"


def test_metrics_collector_counters_and_histograms():
    collector = MetricsCollector()
    collector.reset_all()

    # 1. Record HTTP requests
    collector.record_http_request(200, 45.2)
    collector.record_http_request(200, 52.8)
    collector.record_http_request(500, 120.5)

    summary = collector.get_summary()
    assert summary["http"]["requests_total"] == 3
    assert summary["http"]["errors_total"] == 1
    assert summary["http"]["status_counts"][200] == 2
    assert summary["http"]["status_counts"][500] == 1
    assert summary["http"]["latency"]["count"] == 3
    assert summary["http"]["latency"]["p50_ms"] > 0

    # 2. Record database & AI queries
    collector.record_db_query(8.5, error=False)
    collector.record_ai_request(250.0, error=False)
    collector.record_guardrail_block()
    collector.record_quota_block()

    updated = collector.get_summary()
    assert updated["database"]["queries_total"] == 1
    assert updated["ai_gateway"]["requests_total"] == 1
    assert updated["guardrails"]["blocks_total"] == 1
    assert updated["auth_and_quotas"]["quota_blocks_total"] == 1


def test_percentile_calculations():
    values = [10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0, 90.0, 100.0]
    p50 = calculate_percentile(values, 50.0)
    p95 = calculate_percentile(values, 95.0)
    p99 = calculate_percentile(values, 99.0)

    assert 50.0 <= p50 <= 60.0
    assert 90.0 <= p95 <= 100.0
    assert 95.0 <= p99 <= 100.0


def test_tracing_and_span_lifecycle():
    tracer = Tracer()
    tracer.clear()

    with tracer.start_span("gateway_reasoning", tags={"model": "gpt-4o-mini"}) as span:
        assert span.name == "gateway_reasoning"
        assert span.tags["model"] == "gpt-4o-mini"
        span.set_tag("tokens", 150)

    spans = tracer.get_recent_spans()
    assert len(spans) == 1
    assert spans[0]["name"] == "gateway_reasoning"
    assert spans[0]["duration_ms"] >= 0
    assert spans[0]["status"] == "ok"
    assert spans[0]["tags"]["tokens"] == 150


def test_system_health_inspector():
    liveness = SystemHealthInspector.inspect_liveness()
    assert liveness["status"] == "alive"
    assert liveness["service"] == "atlas-api"

    is_ready, readiness = SystemHealthInspector.inspect_readiness()
    assert "components" in readiness
    assert "database" in readiness["components"]
    assert "ai_gateway" in readiness["components"]
