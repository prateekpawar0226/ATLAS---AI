"""Security incidents, findings review, and explicit risk acceptance services."""

from typing import List, Optional, Dict, Any
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.security import SecurityIncident, SecurityReview, RiskAcceptance


class SecurityIncidentService:
    """Manages technical security incident containment and alert logging."""

    @staticmethod
    def create_incident(
        db: Session,
        category: str,
        severity: str,
        summary: str,
        organization_id: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
        evidence_reference: Optional[str] = None,
    ) -> SecurityIncident:
        incident = SecurityIncident(
            organization_id=organization_id,
            category=category,
            severity=severity,
            summary=summary,
            details=details or {},
            evidence_reference=evidence_reference,
            status="DETECTED",
            detected_at=datetime.now(timezone.utc),
        )
        db.add(incident)
        db.commit()
        db.refresh(incident)
        return incident

    @staticmethod
    def update_incident_status(
        db: Session,
        incident_id: str,
        status: str,
        details_update: Optional[Dict[str, Any]] = None,
    ) -> Optional[SecurityIncident]:
        incident = db.query(SecurityIncident).filter(SecurityIncident.id == incident_id).first()
        if not incident:
            return None

        incident.status = status
        if status == "CLOSED":
            incident.resolved_at = datetime.now(timezone.utc)

        if details_update:
            current_details = dict(incident.details or {})
            current_details.update(details_update)
            incident.details = current_details

        db.commit()
        db.refresh(incident)
        return incident

    @staticmethod
    def list_incidents(
        db: Session,
        organization_id: Optional[str] = None,
        status: Optional[str] = None,
        limit: int = 50,
    ) -> List[SecurityIncident]:
        q = db.query(SecurityIncident)
        if organization_id:
            q = q.filter(
                (SecurityIncident.organization_id == organization_id) | (SecurityIncident.organization_id.is_(None))
            )
        if status:
            q = q.filter(SecurityIncident.status == status)
        return q.order_by(SecurityIncident.detected_at.desc()).limit(limit).all()


class SecurityReviewService:
    """Tracks security review findings and authorized risk acceptance records."""

    @staticmethod
    def create_review(
        db: Session,
        title: str,
        severity: str,
        affected_component: str,
        control_id: Optional[str] = None,
        organization_id: Optional[str] = None,
        mitigation_plan: Optional[str] = None,
        evidence: Optional[Dict[str, Any]] = None,
    ) -> SecurityReview:
        review = SecurityReview(
            organization_id=organization_id,
            control_id=control_id,
            title=title,
            severity=severity,
            status="OPEN",
            affected_component=affected_component,
            mitigation_plan=mitigation_plan,
            evidence=evidence or {},
        )
        db.add(review)
        db.commit()
        db.refresh(review)
        return review

    @staticmethod
    def list_reviews(
        db: Session,
        organization_id: Optional[str] = None,
        status: Optional[str] = None,
    ) -> List[SecurityReview]:
        q = db.query(SecurityReview)
        if organization_id:
            q = q.filter(
                (SecurityReview.organization_id == organization_id) | (SecurityReview.organization_id.is_(None))
            )
        if status:
            q = q.filter(SecurityReview.status == status)
        return q.order_by(SecurityReview.created_at.desc()).all()

    @staticmethod
    def accept_risk(
        db: Session,
        review_id: str,
        risk_description: str,
        justification: str,
        expires_at: datetime,
        owner_role: str = "OWNER",
        organization_id: Optional[str] = None,
    ) -> RiskAcceptance:
        review = db.query(SecurityReview).filter(SecurityReview.id == review_id).first()
        if not review:
            raise ValueError(f"Security review finding {review_id} not found.")

        # Update review status to ACCEPTED_RISK
        review.status = "ACCEPTED_RISK"

        risk = RiskAcceptance(
            organization_id=organization_id or review.organization_id,
            review_id=review.id,
            risk_description=risk_description,
            justification=justification,
            owner_role=owner_role,
            status="ACTIVE",
            expires_at=expires_at,
        )
        db.add(risk)
        db.commit()
        db.refresh(risk)
        return risk
