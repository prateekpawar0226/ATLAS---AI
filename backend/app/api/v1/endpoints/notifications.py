"""User notifications endpoints."""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.auth.dependencies import (
    get_current_user,
    get_current_org_context,
)
from app.auth.context import OrganizationContext
from app.models.user import User
from app.experience.notification_service import NotificationService

router = APIRouter()


@router.get("", response_model=Dict[str, Any])
def list_notifications(
    unread_only: bool = Query(False),
    limit: int = Query(30, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """List real event notifications for current user within active organization."""
    notifications = NotificationService.list_notifications(
        db=db,
        organization_id=org_ctx.organization_id,
        user_id=current_user.id,
        limit=limit,
        unread_only=unread_only,
    )
    unread_count = len([n for n in notifications if not n.is_read])
    return {
        "notifications": [n.to_dict() for n in notifications],
        "unread_count": unread_count,
    }


@router.patch("/{notification_id}/read", response_model=Dict[str, Any])
def mark_notification_read(
    notification_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Mark a specific notification as read."""
    notification = NotificationService.mark_as_read(
        db=db,
        notification_id=notification_id,
        organization_id=org_ctx.organization_id,
    )
    if not notification:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    return notification.to_dict()


@router.post("/mark-all-read", response_model=Dict[str, Any])
def mark_all_notifications_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    org_ctx: OrganizationContext = Depends(get_current_org_context),
):
    """Mark all unread notifications as read for current user."""
    updated = NotificationService.mark_all_as_read(
        db=db,
        organization_id=org_ctx.organization_id,
        user_id=current_user.id,
    )
    return {"updated_count": updated, "message": "All notifications marked as read"}
