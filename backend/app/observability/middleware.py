"""Observability ASGI middleware providing request correlation, structured access logging, and metrics recording."""

import time
import uuid
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.observability.correlation import (
    request_id_ctx_var,
    tenant_id_ctx_var,
    user_id_ctx_var,
)
from app.observability.metrics import metrics_collector
from app.observability.logging import logger


class ObservabilityMiddleware(BaseHTTPMiddleware):
    """Integrated observability middleware tracking correlation IDs, access logs, and metrics."""

    async def dispatch(self, request: Request, call_next) -> Response:
        start_time = time.perf_counter()

        # 1. Extract or generate Request Correlation ID
        incoming_id = request.headers.get("X-Request-ID") or request.headers.get("X-Correlation-ID")
        req_id = incoming_id if incoming_id else f"req_{uuid.uuid4().hex[:12]}"

        # 2. Extract active tenant / user header if present
        tenant_id = request.headers.get("X-Organization-ID")
        user_id = request.headers.get("X-User-ID")

        # 3. Set ContextVars for logging & downstream services
        req_token = request_id_ctx_var.set(req_id)
        tenant_token = tenant_id_ctx_var.set(tenant_id)
        user_token = user_id_ctx_var.set(user_id)

        request.state.request_id = req_id

        status_code = 500
        try:
            response: Response = await call_next(request)
            status_code = response.status_code
            response.headers["X-Request-ID"] = req_id
            return response
        except Exception as exc:
            logger.error("Unhandled exception during request processing: %s", str(exc), exc_info=True)
            raise
        finally:
            duration_ms = round((time.perf_counter() - start_time) * 1000, 2)

            # Record in metrics collector
            metrics_collector.record_http_request(status_code, duration_ms)

            # Structured access log entry
            log_record = logging.LogRecord(
                name="atlas.access",
                level=logging.INFO if status_code < 400 else logging.WARNING if status_code < 500 else logging.ERROR,
                pathname="",
                lineno=0,
                msg=f"{request.method} {request.url.path} -> {status_code} ({duration_ms}ms)",
                args=(),
                exc_info=None,
            )
            log_record.http_method = request.method
            log_record.route = request.url.path
            log_record.status_code = status_code
            log_record.latency_ms = duration_ms
            log_record.client_ip = request.client.host if request.client else "unknown"

            logger.handle(log_record)

            # Reset ContextVars
            request_id_ctx_var.reset(req_token)
            tenant_id_ctx_var.reset(tenant_token)
            user_id_ctx_var.reset(user_token)
