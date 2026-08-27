"""Security management endpoints for Technical Security Posture, Controls, Incidents, and Sessions."""

from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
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
from app.models.refresh_token import RefreshToken
from app.models.security import SecurityControl, SecurityIncident, SecurityReview, RiskAcceptance
from app.security.controls.posture import calculate_security_posture
from app.security.controls.registry import seed_default_security_controls
from app.security.threat_model.classification import THREAT_MODEL, ASSET_INVENTORY
from app.security.incidents.service import SecurityIncidentService, SecurityReviewService


router = APIRouter()


# Schemas
class SecurityControlUpdate(BaseModel):
    implementation_status: Optional[str] = Field(None, description="IMPLEMENTED, PARTIALLY_IMPLEMENTED, NOT_IMPLEMENTED, EXTERNAL_PROCESS_REQUIRED")
    evidence_reference: Optional[str] = None


class SecurityIncidentCreate(BaseModel):
    category: str = Field(..., description="SECURITY, DATA_LEAK, AUTHENTICATION, AUTHORIZATION, CONNECTOR, AI_SAFETY, AVAILABILITY, DATA_CORRUPTION")
    severity: str = Field("MEDIUM", description="CRITICAL, HIGH, MEDIUM, LOW")
    summary: str
    details: Optional[Dict[str, Any]] = None
    evidence_reference: Optional[str] = None


class SecurityIncidentUpdate(BaseModel):
    status: str = Field(..., description="DETECTED, TRIAGED, CONTAINED, RECOVERED, CLOSED")
    details_update: Optional[Dict[str, Any]] = None


class SecurityReviewCreate(BaseModel):
    title: str
    severity: str = "MEDIUM"
    affected_component: str
    control_id: Optional[str] = None
    mitigation_plan: Optional[str] = None
    evidence: Optional[Dict[str, Any]] = None


class RiskAcceptanceCreate(BaseModel):
    risk_description: str
    justification: str
    expires_at: datetime


# Endpoints
@router.get("/posture", response_model=Dict[str, Any])
def get_security_posture(
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.SECURITY_VIEW_POSTURE)),
):
    """Returns the deterministic ATLAS Technical Security Posture Score and control overview."""
    return calculate_security_posture(db)


@router.get("/controls", response_model=List[Dict[str, Any]])
def list_security_controls(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.SECURITY_VIEW_POSTURE)),
):
    """Lists technical security controls and implementation statuses."""
    seed_default_security_controls(db)
    q = db.query(SecurityControl)
    if category:
        q = q.filter(SecurityControl.category == category.upper())
    controls = q.order_by(SecurityControl.control_id.asc()).all()
    return [c.to_dict() for c in controls]


@router.patch("/controls/{control_id}", response_model=Dict[str, Any])
def update_security_control(
    control_id: str,
    body: SecurityControlUpdate,
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.SECURITY_MANAGE_CONTROLS)),
):
    """Updates the verification status or evidence reference for a security control."""
    ctrl = db.query(SecurityControl).filter(SecurityControl.control_id == control_id).first()
    if not ctrl:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Control {control_id} not found.")

    if body.implementation_status:
        ctrl.implementation_status = body.implementation_status
    if body.evidence_reference is not None:
        ctrl.evidence_reference = body.evidence_reference
    ctrl.last_verified_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(ctrl)
    return ctrl.to_dict()


@router.get("/threat-model", response_model=Dict[str, Any])
def get_threat_model(
    context: OrganizationContext = Depends(require_permission(Permission.SECURITY_VIEW_POSTURE)),
):
    """Returns technical asset sensitivity inventory and threat model matrix."""
    return {
        "assets": ASSET_INVENTORY,
        "threats": THREAT_MODEL,
    }


@router.get("/incidents", response_model=List[Dict[str, Any]])
def list_incidents(
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.SECURITY_VIEW_POSTURE)),
):
    """Lists security incidents scoped to the active organization."""
    incidents = SecurityIncidentService.list_incidents(
        db=db,
        organization_id=context.organization_id,
        status=status_filter,
    )
    return [i.to_dict() for i in incidents]


@router.post("/incidents", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def create_incident(
    body: SecurityIncidentCreate,
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.SECURITY_MANAGE_INCIDENTS)),
):
    """Logs a new technical security incident."""
    incident = SecurityIncidentService.create_incident(
        db=db,
        organization_id=context.organization_id,
        category=body.category,
        severity=body.severity,
        summary=body.summary,
        details=body.details,
        evidence_reference=body.evidence_reference,
    )
    return incident.to_dict()


@router.patch("/incidents/{incident_id}", response_model=Dict[str, Any])
def update_incident(
    incident_id: str,
    body: SecurityIncidentUpdate,
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.SECURITY_MANAGE_INCIDENTS)),
):
    """Updates security incident status and resolution details."""
    incident = SecurityIncidentService.update_incident_status(
        db=db,
        incident_id=incident_id,
        status=body.status,
        details_update=body.details_update,
    )
    if not incident:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Incident not found.")
    return incident.to_dict()


@router.get("/reviews", response_model=List[Dict[str, Any]])
def list_reviews(
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.SECURITY_VIEW_POSTURE)),
):
    """Lists security review findings and mitigation records."""
    reviews = SecurityReviewService.list_reviews(
        db=db,
        organization_id=context.organization_id,
        status=status_filter,
    )
    return [
        {
            "id": r.id,
            "title": r.title,
            "severity": r.severity,
            "status": r.status,
            "affected_component": r.affected_component,
            "control_id": r.control_id,
            "mitigation_plan": r.mitigation_plan,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        }
        for r in reviews
    ]


@router.post("/reviews/{review_id}/accept-risk", response_model=Dict[str, Any])
def accept_security_risk(
    review_id: str,
    body: RiskAcceptanceCreate,
    db: Session = Depends(get_db),
    context: OrganizationContext = Depends(require_permission(Permission.SECURITY_MANAGE_REVIEWS)),
):
    """Explicitly accepts a residual security risk with justification and expiration."""
    try:
        risk = SecurityReviewService.accept_risk(
            db=db,
            review_id=review_id,
            risk_description=body.risk_description,
            justification=body.justification,
            expires_at=body.expires_at,
            owner_role=context.role,
            organization_id=context.organization_id,
        )
        return {
            "id": risk.id,
            "review_id": risk.review_id,
            "status": risk.status,
            "expires_at": risk.expires_at.isoformat(),
            "created_at": risk.created_at.isoformat() if risk.created_at else None,
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/sessions", response_model=List[Dict[str, Any]])
def list_user_sessions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Lists active authentication sessions for the currently authenticated user."""
    tokens = db.query(RefreshToken).filter(
        RefreshToken.user_id == current_user.id,
        RefreshToken.revoked_at.is_(None),
        RefreshToken.expires_at > datetime.now(timezone.utc),
    ).order_by(RefreshToken.created_at.desc()).all()

    return [
        {
            "id": t.id,
            "user_id": t.user_id,
            "token_fingerprint": t.token_hash[:12] + "...",
            "created_at": t.created_at.isoformat() if t.created_at else None,
            "expires_at": t.expires_at.isoformat() if t.expires_at else None,
            "is_revoked": t.revoked_at is not None,
        }
        for t in tokens
    ]


@router.delete("/sessions/{session_id}", response_model=Dict[str, Any])
def revoke_user_session(
    session_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Self-service endpoint to invalidate an active refresh token session."""
    token = db.query(RefreshToken).filter(
        RefreshToken.id == session_id,
        RefreshToken.user_id == current_user.id,
    ).first()
    if not token:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session token not found.")

    token.revoked_at = datetime.now(timezone.utc)
    db.commit()
    return {"status": "REVOKED", "session_id": session_id}

