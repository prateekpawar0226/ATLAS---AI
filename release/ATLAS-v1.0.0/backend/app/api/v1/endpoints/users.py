"""User profile management endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.auth.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import UserProfileResponse, UserProfileUpdateRequest
from app.services.auth_service import auth_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserProfileResponse)
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfileResponse:
    """Retrieves current user identity, display name, and organization memberships."""
    data = auth_service.get_me(db=db, user_id=current_user.id)
    return UserProfileResponse(**data)


@router.patch("/me", response_model=UserProfileResponse)
def update_current_user_profile(
    payload: UserProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfileResponse:
    """Updates user display name."""
    try:
        auth_service.update_profile(db=db, user_id=current_user.id, display_name=payload.display_name)
        data = auth_service.get_me(db=db, user_id=current_user.id)
        return UserProfileResponse(**data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
