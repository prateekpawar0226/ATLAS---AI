"""Product analytics & activation telemetry endpoints."""

from typing import Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.auth.dependencies import (
    get_current_user,
    get_current_org_context,
)
from app.auth.context import OrganizationContext
from app.models.user import User
from app.experience.analytics_service import ProductAnalyticsService

router = APIRouter()


@router.get("/overview", response_model=Dict[str, Any])
def get_product_analytics_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Retrieve privacy-preserving product activation metrics for current tenant."""
    metrics = ProductAnalyticsService.get_activation_metrics(
        db=db,
        organization_id=org_ctx.organization_id,
    )
    return metrics
