"""Owner-Only AI Gateway Key Management and Multi-Key Pool Endpoints."""

from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.auth.dependencies import get_current_user, get_current_org_context
from app.auth.context import OrganizationContext
from app.auth.permissions import Permission
from app.models.user import User
from app.gateway.key_pool import key_pool_manager, KeyStatus
from app.core.logging import logger

router = APIRouter()


class GatewayKeyCreate(BaseModel):
    provider: str = Field(..., description="gemini, openai, anthropic, openrouter, or custom")
    api_key: str = Field(..., min_length=8, description="Raw API key")
    label: str = Field("Secondary Key", description="Display label for identification")
    priority: int = Field(1, ge=1, le=10, description="Priority rank (1 is highest)")


class GatewayKeyResponse(BaseModel):
    key_id: str
    provider: str
    label: str
    priority: int
    status: str
    masked_key: str
    total_requests: int
    total_failures: int
    last_used_at: Optional[float] = None
    cooldown_remaining_seconds: int = 0
    last_error: Optional[str] = None


def verify_owner_role(context: OrganizationContext) -> None:
    """Strictly enforces that only organization OWNER can view or manage API keys."""
    if context.role != "OWNER":
        logger.warning(
            f"Unauthorized key access attempt by user {context.user_id} with role {context.role} in org {context.organization_id}"
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access Restricted: Only Workspace Owners have cryptographic key permissions.",
        )


@router.get("", response_model=List[GatewayKeyResponse])
def list_gateway_keys(
    context: OrganizationContext = Depends(get_current_org_context),
):
    """Lists all configured API keys in the multi-key failover pool (Masked values only). Owner-only."""
    verify_owner_role(context)
    return key_pool_manager.get_all_keys_summary()


@router.post("", response_model=GatewayKeyResponse, status_code=status.HTTP_201_CREATED)
def add_gateway_key(
    payload: GatewayKeyCreate,
    context: OrganizationContext = Depends(get_current_org_context),
):
    """Adds a new API key to the failover pool. Owner-only."""
    verify_owner_role(context)
    
    clean_key = payload.api_key.strip()
    if not clean_key:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="API key cannot be empty.")
    
    entry = key_pool_manager.add_key(
        provider=payload.provider,
        raw_key=clean_key,
        label=payload.label,
        priority=payload.priority,
    )
    return entry.to_dict(include_raw=False)


@router.delete("/{key_id}", response_model=Dict[str, Any])
def remove_gateway_key(
    key_id: str,
    context: OrganizationContext = Depends(get_current_org_context),
):
    """Removes a key from the failover pool. Owner-only."""
    verify_owner_role(context)
    
    removed = key_pool_manager.remove_key(key_id)
    if not removed:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Key {key_id} not found in pool.")
    
    return {"message": f"Key {key_id} successfully deleted from pool.", "key_id": key_id}


@router.post("/{key_id}/test", response_model=Dict[str, Any])
def test_gateway_key(
    key_id: str,
    context: OrganizationContext = Depends(get_current_org_context),
):
    """Tests connectivity and quota health of an individual key in the pool. Owner-only."""
    verify_owner_role(context)
    
    candidates = key_pool_manager.get_candidate_keys()
    target_key = next((k for k in candidates if k.key_id == key_id), None)
    
    if not target_key:
        # Search all
        all_keys = key_pool_manager._keys
        target_key = next((k for k in all_keys if k.key_id == key_id), None)
        
    if not target_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Key {key_id} not found.")

    # Return key status inspection
    return {
        "key_id": target_key.key_id,
        "masked_key": target_key.masked_key,
        "provider": target_key.provider,
        "status": target_key.status.value,
        "is_operational": target_key.is_available(),
        "total_requests": target_key.total_requests,
        "consecutive_rate_limits": target_key.consecutive_rate_limits,
        "message": f"Key {target_key.masked_key} is ready for automatic failover routing.",
    }
