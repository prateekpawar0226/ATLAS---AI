"""Tenant-safe global search endpoint."""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.auth.dependencies import (
    get_current_user,
    get_current_org_context,
)
from app.auth.context import OrganizationContext
from app.models.user import User
from app.experience.search_service import GlobalSearchService

router = APIRouter()


@router.get("", response_model=Dict[str, Any])
def global_search(
    q: str = Query(..., min_length=1, max_length=100, description="Search query string"),
    limit: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Execute tenant-scoped unified search across employees, tasks, knowledge, connectors, and insights."""
    results = GlobalSearchService.search_tenant_resources(
        db=db,
        organization_id=org_ctx.organization_id,
        query=q,
        limit=limit,
    )
    return {
        "query": q,
        "organization_id": org_ctx.organization_id,
        "total_results": len(results),
        "results": results,
    }
