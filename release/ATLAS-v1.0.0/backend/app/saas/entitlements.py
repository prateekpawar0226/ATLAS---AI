"""Entitlement types, resolution, and capability validation for SaaS Control Plane."""

from typing import Dict, Any, Optional, Union


STANDARD_ENTITLEMENT_KEYS = [
    "AI_EMPLOYEES",
    "USERS",
    "DOCUMENT_STORAGE",
    "DOCUMENT_COUNT",
    "TASK_EXECUTIONS",
    "WORKFLOW_EXECUTIONS",
    "CONNECTORS",
    "MEMORY_STORAGE",
    "KNOWLEDGE_SEARCH",
    "ADVANCED_ANALYTICS",
    "SECURITY_ANALYTICS",
    "DATA_EXPORT",
    "API_ACCESS",
    "CUSTOM_AI_EMPLOYEE",
    "HUMAN_APPROVAL",
    "PRIORITY_EXECUTION",
]


def resolve_entitlements(
    base_entitlements: Dict[str, Any],
    custom_overrides: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Merges base plan version entitlements with tenant-specific custom overrides."""
    resolved = dict(base_entitlements)
    if custom_overrides and isinstance(custom_overrides, dict):
        for k, v in custom_overrides.items():
            resolved[k] = v
    return resolved


def is_feature_entitled(
    resolved_entitlements: Dict[str, Any],
    feature_key: str,
) -> bool:
    """Checks whether a boolean or limit-based feature entitlement is active and accessible."""
    val = resolved_entitlements.get(feature_key)
    if val is None:
        return False
    if isinstance(val, bool):
        return val
    if isinstance(val, str) and val.upper() == "UNLIMITED":
        return True
    if isinstance(val, (int, float)):
        return val > 0 or val == -1
    return bool(val)


def get_entitlement_numeric_limit(
    resolved_entitlements: Dict[str, Any],
    entitlement_key: str,
    default: float = 0.0,
) -> float:
    """Retrieves numeric limit for an entitlement, returning -1 for UNLIMITED."""
    val = resolved_entitlements.get(entitlement_key, default)
    if isinstance(val, str) and val.upper() == "UNLIMITED":
        return -1.0
    if isinstance(val, (int, float)):
        return float(val)
    return default
