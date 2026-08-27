"""Feature flags evaluation endpoint."""

from typing import Dict, Any, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.experience.feature_flag_service import FeatureFlagService

router = APIRouter()


@router.get("", response_model=Dict[str, Any])
def get_feature_flags(
    organization_id: Optional[str] = Query(None, description="Optional organization ID for targeted flags"),
    db: Session = Depends(get_db),
):
    """Retrieve active feature flags for the requested organization or global defaults."""
    flags = FeatureFlagService.get_flags_for_organization(db=db, organization_id=organization_id)
    return {"flags": flags}
