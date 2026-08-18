"""Structured JSON logging and secret redaction for ATLAS."""

import json
import logging
import re
import sys
from datetime import datetime, timezone
from typing import Any, Dict, Optional
from contextvars import ContextVar
from app.core.config import settings

# Context variable for request correlation ID
request_id_ctx_var: ContextVar[Optional[str]] = ContextVar("request_id", default=None)

# Patterns for secret masking in logs
SECRET_PATTERNS = [
    (re.compile(r"Bearer\s+[A-Za-z0-9\-_=]+\.[A-Za-z0-9\-_=]+\.?[A-Za-z0-9\-_=]*", re.IGNORECASE), "Bearer [REDACTED]"),
    (re.compile(r"(password|passwd|pwd)[\"':\s=]+([^,\s\"'\}]+)", re.IGNORECASE), r'\1: "[REDACTED]"'),
    (re.compile(r"(api[_-]?key|secret[_-]?key|token)[\"':\s=]+([^,\s\"'\}]+)", re.IGNORECASE), r'\1: "[REDACTED]"'),
    (re.compile(r"-----BEGIN (RSA |EC )?PRIVATE KEY-----[\s\S]+?-----END (RSA |EC )?PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
    (re.compile(r"sk-[A-Za-z0-9_-]{20,}"), "[REDACTED_OPENAI_KEY]"),
    (re.compile(r"ghp_[A-Za-z0-9]{36}"), "[REDACTED_GITHUB_KEY]"),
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
        log_obj: Dict[str, Any] = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "environment": settings.ENVIRONMENT,
            "service": "atlas-backend",
        }
        if req_id:
            log_obj["request_id"] = req_id

        if record.exc_info and settings.DEBUG:
            log_obj["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_obj)


def setup_logging() -> logging.Logger:
    """Configures application logging based on environment and format settings."""
    log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)

    # Remove existing handlers to avoid duplicate lines
    for h in list(root_logger.handlers):
        root_logger.removeHandler(h)

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)
    handler.addFilter(SensitiveDataFilter())

    if settings.LOG_FORMAT.lower() == "json":
        handler.setFormatter(JSONFormatter())
    else:
        text_format = "%(asctime)s - [%(levelname)s] - %(name)s - %(message)s"
        handler.setFormatter(logging.Formatter(text_format, datefmt="%Y-%m-%d %H:%M:%S"))

    root_logger.addHandler(handler)

    app_logger = logging.getLogger("atlas")
    app_logger.setLevel(log_level)
    return app_logger


logger = setup_logging()
