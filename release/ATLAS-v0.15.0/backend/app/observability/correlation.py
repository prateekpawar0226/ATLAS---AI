"""Request correlation ID and tenant context management for distributed tracing and logging."""

import uuid
from contextvars import ContextVar
from typing import Optional

# Context variable for request correlation ID
request_id_ctx_var: ContextVar[Optional[str]] = ContextVar("request_id", default=None)

# Context variables for active tenant and user
tenant_id_ctx_var: ContextVar[Optional[str]] = ContextVar("tenant_id", default=None)
user_id_ctx_var: ContextVar[Optional[str]] = ContextVar("user_id", default=None)


def get_correlation_id() -> str:
    """Returns the current request correlation ID or generates a fallback ID."""
    req_id = request_id_ctx_var.get()
    if not req_id:
        req_id = f"req_{uuid.uuid4().hex[:12]}"
        request_id_ctx_var.set(req_id)
    return req_id


def set_correlation_id(request_id: str) -> None:
    """Sets the current request correlation ID."""
    request_id_ctx_var.set(request_id)


def get_current_tenant_id() -> Optional[str]:
    """Returns the active organization / tenant ID in current context."""
    return tenant_id_ctx_var.get()


def set_current_tenant_id(tenant_id: Optional[str]) -> None:
    """Sets the active organization / tenant ID in current context."""
    tenant_id_ctx_var.set(tenant_id)


def get_current_user_id() -> Optional[str]:
    """Returns the active authenticated user ID in current context."""
    return user_id_ctx_var.get()


def set_current_user_id(user_id: Optional[str]) -> None:
    """Sets the active authenticated user ID in current context."""
    user_id_ctx_var.set(user_id)
