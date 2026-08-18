"""Privacy service managing technical privacy settings and customer deletion requests."""

from typing import Optional, Dict, Any
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.models.privacy import PrivacySetting, DataDeletionRequest
from app.core.config import settings


class PrivacyService:
    """Coordinates organization-level privacy controls, retention settings, and deletion workflows."""

    @staticmethod
    def get_or_create_settings(db: Session, organization_id: str) -> PrivacySetting:
        privacy_setting = db.query(PrivacySetting).filter(
            PrivacySetting.organization_id == organization_id
        ).first()

        if not privacy_setting:
            privacy_setting = PrivacySetting(
                organization_id=organization_id,
                conversation_retention_days=settings.PRIVACY_DEFAULT_CONVERSATION_RETENTION_DAYS,
                memory_retention_days=settings.PRIVACY_DEFAULT_MEMORY_RETENTION_DAYS,
                audit_retention_days=settings.PRIVACY_DEFAULT_AUDIT_RETENTION_DAYS,
                analytics_participation=True,
                data_processing_status="ACTIVE",
                connector_data_handling="DATA_MINIMIZED",
            )
            db.add(privacy_setting)
            db.commit()
            db.refresh(privacy_setting)

        return privacy_setting

    @staticmethod
    def update_settings(
        db: Session,
        organization_id: str,
        conversation_retention_days: Optional[int] = None,
        memory_retention_days: Optional[int] = None,
        audit_retention_days: Optional[int] = None,
        analytics_participation: Optional[bool] = None,
        connector_data_handling: Optional[str] = None,
    ) -> PrivacySetting:
        privacy_setting = PrivacyService.get_or_create_settings(db, organization_id)

        if conversation_retention_days is not None:
            privacy_setting.conversation_retention_days = max(1, conversation_retention_days)
        if memory_retention_days is not None:
            privacy_setting.memory_retention_days = max(1, memory_retention_days)
        if audit_retention_days is not None:
            privacy_setting.audit_retention_days = max(1, audit_retention_days)
        if analytics_participation is not None:
            privacy_setting.analytics_participation = analytics_participation
        if connector_data_handling is not None:
            privacy_setting.connector_data_handling = connector_data_handling

        db.commit()
        db.refresh(privacy_setting)
        return privacy_setting

    @staticmethod
    def request_data_deletion(
        db: Session,
        organization_id: str,
        user_id: Optional[str] = None,
        scope: str = "ORGANIZATION",
        grace_period_days: int = 14,
    ) -> DataDeletionRequest:
        scheduled_for = datetime.now(timezone.utc) + timedelta(days=grace_period_days)
        req = DataDeletionRequest(
            organization_id=organization_id,
            requested_by_user_id=user_id,
            scope=scope,
            status="REQUESTED",
            scheduled_for=scheduled_for,
        )
        db.add(req)
        db.commit()
        db.refresh(req)
        return req
