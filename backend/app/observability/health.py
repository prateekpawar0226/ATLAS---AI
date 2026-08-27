"""Comprehensive health model and readiness inspection for ATLAS."""

from datetime import datetime, timezone
from typing import Any, Dict, Tuple
from app.core.config import settings
from app.db.session import check_database_health
from app.core.storage_health import get_storage_health
from app.connectors.registry import connector_registry


class SystemHealthInspector:
    """Aggregates multi-component health and readiness inspections."""

    @classmethod
    def inspect_liveness(cls) -> Dict[str, Any]:
        """Process liveness: confirms the application process is running."""
        return {
            "status": "alive",
            "service": "atlas-api",
            "version": settings.VERSION,
            "environment": getattr(settings, "ENVIRONMENT", "development"),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    @classmethod
    def inspect_readiness(cls) -> Tuple[bool, Dict[str, Any]]:
        """Readiness probe: validates required dependencies necessary for serving traffic."""
        from app.gateway.gateway import get_ai_gateway
        db_health = check_database_health()
        storage_health = get_storage_health()

        # Check AI Gateway provider readiness
        gateway = get_ai_gateway()
        ai_ready = gateway.provider is not None

        # Check Connectors registry readiness
        available_connectors = connector_registry.list_connectors()
        connectors_ready = len(available_connectors) >= 0

        is_db_connected = db_health.get("status") == "connected"
        is_ready = is_db_connected and ai_ready

        payload = {
            "status": "ready" if is_ready else "not_ready",
            "service": "atlas-api",
            "version": settings.VERSION,
            "environment": getattr(settings, "ENVIRONMENT", "development"),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "components": {
                "database": db_health,
                "storage": storage_health,
                "ai_gateway": {
                    "status": "configured" if ai_ready else "unconfigured",
                    "model": getattr(settings, "AI_MODEL", "mock"),
                },
                "connectors": {
                    "status": "operational",
                    "registered_count": len(available_connectors),
                },
            },
        }

        return is_ready, payload

    @classmethod
    def inspect_full_health(cls) -> Dict[str, Any]:
        """Summarized system health inspection for monitoring dashboards."""
        is_ready, readiness_data = cls.inspect_readiness()
        return {
            "status": "ok" if is_ready else "degraded",
            "service": "atlas-api",
            "version": settings.VERSION,
            "environment": getattr(settings, "ENVIRONMENT", "development"),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "database": readiness_data["components"]["database"],
            "components": readiness_data["components"],
        }
