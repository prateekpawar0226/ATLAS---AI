"""Privacy management endpoints for data retention settings, portability exports, and erasure workflows."""

from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.auth.dependencies import (
    get_current_user,
    get_current_org_context,
    require_permission,
)
from app.auth.context import OrganizationContext
from app.auth.permissions import Permission
from app.models.user import User
from app.models.privacy import DataExportRecord, DataDeletionRequest
from app.privacy.service import PrivacyService
from app.privacy.export import OrganizationDataExportService


router = APIRouter()


# Schemas
class PrivacySettingsUpdate(BaseModel):
    conversation_retention_days: Optional[int] = Field(None, ge=1, le=3650)
    memory_retention_days: Optional[int] = Field(None, ge=1, le=3650)
    audit_retention_days: Optional[int] = Field(None, ge=1, le=3650)
    analytics_participation: Optional[bool] = None
    connector_data_handling: Optional[str] = None


class DataDeletionCreate(BaseModel):
    scope: str = Field("ORGANIZATION", description="ORGANIZATION, USER_DATA, CONVERSATIONS, MEMORIES")
    grace_period_days: int = Field(14, ge=1, le=90)


# Endpoints
@router.get("/settings", response_model=Dict[str, Any])
def get_privacy_settings(
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.PRIVACY_VIEW_SETTINGS)),
):
    """Gets technical privacy and data retention settings for the active organization."""
    settings = PrivacyService.get_or_create_settings(db, context.organization_id)
    return settings.to_dict()


@router.patch("/settings", response_model=Dict[str, Any])
def update_privacy_settings(
    body: PrivacySettingsUpdate,
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.PRIVACY_MANAGE_SETTINGS)),
):
    """Updates technical data retention thresholds and data handling preferences."""
    updated = PrivacyService.update_settings(
        db=db,
        organization_id=context.organization_id,
        conversation_retention_days=body.conversation_retention_days,
        memory_retention_days=body.memory_retention_days,
        audit_retention_days=body.audit_retention_days,
        analytics_participation=body.analytics_participation,
        connector_data_handling=body.connector_data_handling,
    )
    return updated.to_dict()


@router.post("/export", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def request_portability_export(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    context: OrganizationContext = Depends(require_permission(Permission.PRIVACY_REQUEST_EXPORT)),
):
    """Generates an organization data portability export omitting credentials and security keys."""
    export_result = OrganizationDataExportService.generate_portability_export(
        db=db,
        organization_id=context.organization_id,
        requested_by_user_id=current_user.id,
    )
    return export_result


@router.get("/exports", response_model=List[Dict[str, Any]])
def list_exports(
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.PRIVACY_VIEW_SETTINGS)),
):
    """Lists past data portability export requests for the active organization."""
    exports = db.query(DataExportRecord).filter(
        DataExportRecord.organization_id == context.organization_id
    ).order_by(DataExportRecord.created_at.desc()).all()

    return [
        {
            "id": e.id,
            "filename": e.archive_filename,
            "status": e.status,
            "size_bytes": e.size_bytes,
            "sha256": e.sha256,
            "expires_at": e.expires_at.isoformat() if e.expires_at else None,
            "created_at": e.created_at.isoformat() if e.created_at else None,
        }
        for e in exports
    ]


@router.post("/deletion", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def request_data_deletion(
    body: DataDeletionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    context: OrganizationContext = Depends(require_permission(Permission.PRIVACY_REQUEST_DELETION)),
):
    """Schedules an organization data erasure request with a technical grace period."""
    req = PrivacyService.request_data_deletion(
        db=db,
        organization_id=context.organization_id,
        user_id=current_user.id,
        scope=body.scope,
        grace_period_days=body.grace_period_days,
    )
    return {
        "id": req.id,
        "organization_id": req.organization_id,
        "scope": req.scope,
        "status": req.status,
        "scheduled_for": req.scheduled_for.isoformat(),
        "notice": "Erasure request registered. Core immutable security and audit logs are retained for compliance accountability.",
    }


@router.get("/deletions", response_model=List[Dict[str, Any]])
def list_deletions(
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.PRIVACY_VIEW_SETTINGS)),
):
    """Lists scheduled or completed data erasure requests for the active organization."""
    reqs = db.query(DataDeletionRequest).filter(
        DataDeletionRequest.organization_id == context.organization_id
    ).order_by(DataDeletionRequest.created_at.desc()).all()

    return [
        {
            "id": r.id,
            "scope": r.scope,
            "status": r.status,
            "scheduled_for": r.scheduled_for.isoformat() if r.scheduled_for else None,
            "completed_at": r.completed_at.isoformat() if r.completed_at else None,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in reqs
    ]
