"""User notification service."""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.notification import UserNotification


class NotificationService:
    """Manages real event notifications."""

    @classmethod
    def create_notification(
        cls,
        db: Session,
        organization_id: str,
        notification_type: str,
        title: str,
        message: str,
        user_id: Optional[str] = None,
        link: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> UserNotification:
        """Create a new notification for a tenant user or all tenant members."""
        notification = UserNotification(
            organization_id=organization_id,
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            message=message,
            link=link,
            metadata_json=metadata or {},
            is_read=False,
        )
        db.add(notification)
        db.commit()
        db.refresh(notification)
        return notification

    @classmethod
    def list_notifications(
        cls,
        db: Session,
        organization_id: str,
        user_id: str,
        limit: int = 30,
        unread_only: bool = False,
    ) -> List[UserNotification]:
        """List notifications for the given user within their tenant."""
        q = db.query(UserNotification).filter(
            UserNotification.organization_id == organization_id,
            (UserNotification.user_id == user_id) | (UserNotification.user_id.is_(None)),
        )
        if unread_only:
            q = q.filter(UserNotification.is_read.is_(False))
        return q.order_by(UserNotification.created_at.desc()).limit(limit).all()

    @classmethod
    def mark_as_read(
        cls,
        db: Session,
        notification_id: str,
        organization_id: str,
    ) -> Optional[UserNotification]:
        """Mark a notification as read with tenant validation."""
        notification = (
            db.query(UserNotification)
            .filter(
                UserNotification.id == notification_id,
                UserNotification.organization_id == organization_id,
            )
            .first()
        )
        if notification:
            notification.is_read = True
            db.commit()
            db.refresh(notification)
        return notification

    @classmethod
    def mark_all_as_read(
        cls,
        db: Session,
        organization_id: str,
        user_id: str,
    ) -> int:
        """Mark all unread notifications as read for user in organization."""
        updated = (
            db.query(UserNotification)
            .filter(
                UserNotification.organization_id == organization_id,
                (UserNotification.user_id == user_id) | (UserNotification.user_id.is_(None)),
                UserNotification.is_read.is_(False),
            )
            .update({"is_read": True}, synchronize_session=False)
        )
        db.commit()
        return updated
