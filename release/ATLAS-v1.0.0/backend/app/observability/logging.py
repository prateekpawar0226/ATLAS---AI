"""Structured JSON logging and secret redaction for ATLAS."""

import json
import logging
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from app.core.config import settings
from app.observability.correlation import (
    request_id_ctx_var,
    tenant_id_ctx_var,
    user_id_ctx_var,
)

# Comprehensive patterns for secret masking in logs
SECRET_PATTERNS = [
    (re.compile(r"Bearer\s+[A-Za-z0-9\-_=]+\.[A-Za-z0-9\-_=]+\.?[A-Za-z0-9\-_=]*", re.IGNORECASE), "Bearer [REDACTED]"),
    (re.compile(r"Basic\s+[A-Za-z0-9+/=]+", re.IGNORECASE), "Basic [REDACTED]"),
    (re.compile(r"(password|passwd|pwd)[\"':\s=]+([^,\s\"'\}]+)", re.IGNORECASE), r'\1: "[REDACTED]"'),
    (re.compile(r"(api[_-]?key|secret[_-]?key|token)[\"':\s=]+([^,\s\"'\}]+)", re.IGNORECASE), r'\1: "[REDACTED]"'),
    (re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----[\s\S]+?-----END (RSA |EC )?PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
    (re.compile(r"sk-[A-Za-z0-9_-]{20,}"), "[REDACTED_OPENAI_KEY]"),
    (re.compile(r"ghp_[A-Za-z0-9]{36}"), "[REDACTED_GITHUB_KEY]"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9\-]+"), "[REDACTED_SLACK_TOKEN]"),
    (re.compile(r"postgres(ql)?://[^:]+:[^@]+@[^/]+/[^?\s]+", re.IGNORECASE), "postgresql://[REDACTED_USER]:[REDACTED_PASS]@[HOST]/[DB]"),
]


def redact_sensitive_text(text: str) -> str:
    """Masks secrets, passwords, tokens, and private keys from log messages."""
    if not isinstance(text, str):
        return str(text)
    redacted = text
    for pattern, replacement in SECRET_PATTERNS:
        redacted = pattern.sub(replacement, redacted)
    return redacted


class SensitiveDataFilter(logging.Filter):
    """Logging filter that scrubs sensitive secrets from log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact_sensitive_text(record.msg)
        if record.args:
            if isinstance(record.args, dict):
                record.args = {k: redact_sensitive_text(str(v)) if isinstance(v, str) else v for k, v in record.args.items()}
            elif isinstance(record.args, tuple):
                record.args = tuple(redact_sensitive_text(str(a)) if isinstance(a, str) else a for a in record.args)
        return True


class JSONFormatter(logging.Formatter):
    """Formats log records as structured JSON."""

    def format(self, record: logging.LogRecord) -> str:
        req_id = request_id_ctx_var.get()
        tenant_id = tenant_id_ctx_var.get()
        user_id = user_id_ctx_var.get()

        log_obj: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "environment": getattr(settings, "ENVIRONMENT", "development"),
            "service": "atlas-backend",
        }

        if req_id:
            log_obj["request_id"] = req_id
        if tenant_id:
            log_obj["organization_id"] = tenant_id
        if user_id:
            log_obj["user_id"] = user_id

        # Attach HTTP metadata if present on log record
        for attr in ("http_method", "route", "status_code", "latency_ms", "client_ip"):
            if hasattr(record, attr):
                log_obj[attr] = getattr(record, attr)

        if record.exc_info:
            log_obj["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_obj)


def setup_structured_logging(level: Optional[str] = None) -> logging.Logger:
    """Configures structured JSON logging with secret masking."""
    log_level = level or getattr(settings, "LOG_LEVEL", "INFO").upper()

    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level, logging.INFO))

    # Remove existing handlers to avoid duplicate log entries
    for handler in list(root_logger.handlers):
        root_logger.removeHandler(handler)

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(JSONFormatter())
    stream_handler.addFilter(SensitiveDataFilter())
    root_logger.addHandler(stream_handler)

    # Suppress verbose third-party loggers
    logging.getLogger("uvicorn.access").handlers = []
    logging.getLogger("uvicorn.access").propagate = True

    return logging.getLogger("atlas")


# Default logger instance
logger = setup_structured_logging()
