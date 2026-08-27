"""Standardized exceptions for connector operations and error mapping."""

from typing import Optional


class ConnectorError(Exception):
    """Base exception for all connector framework errors."""
    def __init__(self, message: str, connector_type: Optional[str] = None, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.connector_type = connector_type
        self.status_code = status_code


class ConnectorAuthError(ConnectorError):
    """Raised when authentication with the external provider fails, credentials expire, or tokens are revoked."""
    def __init__(self, message: str, connector_type: Optional[str] = None):
        super().__init__(message, connector_type=connector_type, status_code=401)


class ConnectorPermissionError(ConnectorError):
    """Raised when an operation, capability, employee assignment, or tenant boundary violates permissions."""
    def __init__(self, message: str, connector_type: Optional[str] = None):
        super().__init__(message, connector_type=connector_type, status_code=403)


class ConnectorNotFoundError(ConnectorError):
    """Raised when a connector type, connection, or remote resource cannot be found."""
    def __init__(self, message: str, connector_type: Optional[str] = None):
        super().__init__(message, connector_type=connector_type, status_code=404)


class ConnectorTimeoutError(ConnectorError):
    """Raised when an external request exceeds the configured network timeout threshold."""
    def __init__(self, message: str, connector_type: Optional[str] = None):
        super().__init__(message, connector_type=connector_type, status_code=504)


class ConnectorRateLimitError(ConnectorError):
    """Raised when an external provider returns an HTTP 429 rate limit."""
    def __init__(self, message: str, connector_type: Optional[str] = None, retry_after: Optional[int] = None):
        super().__init__(message, connector_type=connector_type, status_code=429)
        self.retry_after = retry_after


class ConnectorUnavailableError(ConnectorError):
    """Raised when the third-party service provider is experiencing an outage or service unavailability."""
    def __init__(self, message: str, connector_type: Optional[str] = None):
        super().__init__(message, connector_type=connector_type, status_code=503)
