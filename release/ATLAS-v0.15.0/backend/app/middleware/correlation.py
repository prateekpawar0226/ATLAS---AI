"""Request correlation ID middleware for end-to-end request tracing."""

import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.core.logging import request_id_ctx_var


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Middleware extracting or generating a unique correlation ID per HTTP request."""

    async def dispatch(self, request: Request, call_next) -> Response:
        # Check incoming header for correlation ID
        incoming_id = request.headers.get("X-Request-ID") or request.headers.get("X-Correlation-ID")
        req_id = incoming_id if incoming_id else f"req_{uuid.uuid4().hex[:12]}"

        # Store in context variable for logging
        token = request_id_ctx_var.set(req_id)
        request.state.request_id = req_id

        try:
            response: Response = await call_next(request)
            response.headers["X-Request-ID"] = req_id
            return response
        finally:
            request_id_ctx_var.reset(token)
