"""Standardized operational error classification, API envelope contracts, and exception handlers."""

import logging
from typing import Any, Dict, Optional
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError, HTTPException
from fastapi.encoders import jsonable_encoder
from app.core.config import settings
from app.core.logging import request_id_ctx_var, logger
from app.saas.exceptions import SaaSError


class ErrorCategory:
    VALIDATION_ERROR = "VALIDATION_ERROR"
    AUTHENTICATION_ERROR = "AUTHENTICATION_ERROR"
    AUTHORIZATION_ERROR = "AUTHORIZATION_ERROR"
    NOT_FOUND = "NOT_FOUND"
    QUOTA_EXCEEDED = "QUOTA_EXCEEDED"
    FEATURE_NOT_ENTITLED = "FEATURE_NOT_ENTITLED"
    ORGANIZATION_SUSPENDED = "ORGANIZATION_SUSPENDED"
    PROVIDER_ERROR = "PROVIDER_ERROR"
    TOOL_ERROR = "TOOL_ERROR"
    CONNECTOR_ERROR = "CONNECTOR_ERROR"
    DATABASE_ERROR = "DATABASE_ERROR"
    TIMEOUT = "TIMEOUT"
    INTERNAL_ERROR = "INTERNAL_ERROR"


def create_error_response(
    status_code: int,
    code: str,
    message: str,
    details: Optional[Any] = None,
    headers: Optional[Dict[str, str]] = None,
    raw_detail: Optional[Any] = None,
) -> JSONResponse:
    """Constructs a standardized, non-leaking JSON error response envelope.
    
    Includes 'detail' for backwards-compatibility with FastAPI client assertions.
    """
    req_id = request_id_ctx_var.get() or "unknown"
    envelope = {
        "detail": raw_detail if raw_detail is not None else message,
        "error": {
            "code": code,
            "message": message,
            "request_id": req_id,
        }
    }
    if details:
        envelope["error"]["details"] = details

    resp_headers = headers or {}
    resp_headers["X-Request-ID"] = req_id

    return JSONResponse(
        status_code=status_code,
        content=jsonable_encoder(envelope),
        headers=resp_headers,
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handles standard FastAPI/Starlette HTTPExceptions with the standardized contract."""
    code_map = {
        status.HTTP_400_BAD_REQUEST: ErrorCategory.VALIDATION_ERROR,
        status.HTTP_401_UNAUTHORIZED: ErrorCategory.AUTHENTICATION_ERROR,
        status.HTTP_403_FORBIDDEN: ErrorCategory.AUTHORIZATION_ERROR,
        status.HTTP_404_NOT_FOUND: ErrorCategory.NOT_FOUND,
        status.HTTP_408_REQUEST_TIMEOUT: ErrorCategory.TIMEOUT,
        status.HTTP_409_CONFLICT: "CONFLICT",
        status.HTTP_422_UNPROCESSABLE_ENTITY: ErrorCategory.VALIDATION_ERROR,
        status.HTTP_502_BAD_GATEWAY: ErrorCategory.PROVIDER_ERROR,
        status.HTTP_504_GATEWAY_TIMEOUT: ErrorCategory.TIMEOUT,
    }
    err_code = code_map.get(exc.status_code, ErrorCategory.INTERNAL_ERROR)
    msg = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
    return create_error_response(
        status_code=exc.status_code,
        code=err_code,
        message=msg,
        headers=exc.headers,
        raw_detail=exc.detail,
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handles request body/parameter validation errors."""
    clean_errors = jsonable_encoder(exc.errors())
    return create_error_response(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        code=ErrorCategory.VALIDATION_ERROR,
        message="Request parameters failed validation.",
        details={"validation_errors": clean_errors},
        raw_detail=clean_errors,
    )


async def saas_exception_handler(request: Request, exc: SaaSError) -> JSONResponse:
    """Handles domain SaaS control plane exceptions."""
    details = {}
    if hasattr(exc, "limit"):
        details["limit"] = getattr(exc, "limit")
    if hasattr(exc, "used"):
        details["used"] = getattr(exc, "used")
    if hasattr(exc, "requested"):
        details["requested"] = getattr(exc, "requested")
    if hasattr(exc, "quota_key"):
        details["quota_key"] = getattr(exc, "quota_key")
    if hasattr(exc, "feature_key"):
        details["feature_key"] = getattr(exc, "feature_key")

    return create_error_response(
        status_code=exc.status_code,
        code=exc.error_code,
        message=exc.message,
        details=details if details else None,
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all unhandled exception handler ensuring zero traceback leakage in production."""
    logger.exception("Unhandled server exception during request processing: %s", exc)

    if settings.DEBUG:
        msg = f"Internal Error: {str(exc)}"
        details = {"type": exc.__class__.__name__}
    else:
        msg = "An internal server error occurred. Please contact system administrator."
        details = None

    return create_error_response(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        code=ErrorCategory.INTERNAL_ERROR,
        message=msg,
        details=details,
    )


from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.exceptions import HTTPException as FastAPIHTTPException


def register_exception_handlers(app: FastAPI) -> None:
    """Registers all standardized exception handlers onto the FastAPI application."""
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(FastAPIHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(SaaSError, saas_exception_handler)
    app.add_exception_handler(Exception, generic_exception_handler)

