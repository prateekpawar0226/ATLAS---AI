"""User UI/UX preferences endpoints."""

from typing import Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.models.user_preference import UserPreference

router = APIRouter()


class UserPreferenceUpdate(BaseModel):
    theme: Optional[str] = Field(None, description="dark, light, or system")
    reduced_motion: Optional[bool] = None
    timezone: Optional[str] = None
    notifications_enabled: Optional[bool] = None
    default_org_id: Optional[str] = None
    default_employee_id: Optional[str] = None
    tour_completed: Optional[bool] = None


@router.get("", response_model=Dict[str, Any])
def get_preferences(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get current user's UI/UX preferences."""
    pref = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not pref:
        pref = UserPreference(
            user_id=current_user.id,
            theme="dark",
            reduced_motion=False,
            timezone="UTC",
            notifications_enabled=True,
            tour_completed=False,
        )
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return pref.to_dict()


@router.patch("", response_model=Dict[str, Any])
def update_preferences(
    payload: UserPreferenceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update current user's UI/UX preferences."""
    pref = db.query(UserPreference).filter(UserPreference.user_id == current_user.id).first()
    if not pref:
        pref = UserPreference(user_id=current_user.id)
        db.add(pref)

    if payload.theme is not None:
        pref.theme = payload.theme
    if payload.reduced_motion is not None:
        pref.reduced_motion = payload.reduced_motion
    if payload.timezone is not None:
        pref.timezone = payload.timezone
    if payload.notifications_enabled is not None:
        pref.notifications_enabled = payload.notifications_enabled
    if payload.default_org_id is not None:
        pref.default_org_id = payload.default_org_id
    if payload.default_employee_id is not None:
        pref.default_employee_id = payload.default_employee_id
    if payload.tour_completed is not None:
        pref.tour_completed = payload.tour_completed

    db.commit()
    db.refresh(pref)
    return pref.to_dict()
