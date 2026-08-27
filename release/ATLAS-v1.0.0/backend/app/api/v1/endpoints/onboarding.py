"""Customer onboarding endpoints."""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.auth.dependencies import (
    get_current_user,
    get_current_org_context,
)
from app.auth.context import OrganizationContext
from app.models.user import User
from app.experience.onboarding_service import OnboardingService
from app.experience.templates import STARTER_EMPLOYEE_TEMPLATES

router = APIRouter()


class StepProgressRequest(BaseModel):
    step_number: int = Field(..., ge=1, le=10)
    step_data: Optional[Dict[str, Any]] = None
    use_case: Optional[str] = None


class SkipStepRequest(BaseModel):
    step_number: int = Field(..., ge=1, le=10)


@router.get("/state")
def get_onboarding_state(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Retrieve current user's onboarding progress in the active organization."""
    progress = OnboardingService.get_or_create_progress(
        db=db,
        user_id=current_user.id,
        organization_id=org_ctx.organization_id,
    )
    return progress.to_dict()


@router.post("/step")
def save_onboarding_step(
    payload: StepProgressRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Save progress for a specific step and advance."""
    progress = OnboardingService.save_step_progress(
        db=db,
        user_id=current_user.id,
        organization_id=org_ctx.organization_id,
        step_number=payload.step_number,
        step_data=payload.step_data,
        use_case=payload.use_case,
    )
    return progress.to_dict()


@router.post("/skip")
def skip_onboarding_step(
    payload: SkipStepRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Skip an optional onboarding step."""
    progress = OnboardingService.skip_step(
        db=db,
        user_id=current_user.id,
        organization_id=org_ctx.organization_id,
        step_number=payload.step_number,
    )
    return progress.to_dict()


@router.post("/complete")
def complete_onboarding(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Explicitly mark onboarding flow as complete."""
    progress = OnboardingService.complete_onboarding(
        db=db,
        user_id=current_user.id,
        organization_id=org_ctx.organization_id,
    )
    return progress.to_dict()


@router.get("/templates")
def list_employee_templates(
    current_user: User = Depends(get_current_user),
):
    """List predefined AI employee starter templates."""
    return {"templates": STARTER_EMPLOYEE_TEMPLATES}
