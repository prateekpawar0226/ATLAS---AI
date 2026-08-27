"""Data access repository for SaaS plans, versions, assignments, usage aggregates, and audit logs."""

import uuid
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy import func, desc
from sqlalchemy.orm import Session
from app.models.saas import (
    Plan,
    PlanVersion,
    OrganizationPlanAssignment,
    UsageRecord,
    QuotaReservation,
    SaaSAuditEvent,
)
from app.models.organization import Organization
from app.saas.plans import seed_default_plans, DEFAULT_PLANS
from app.saas.quotas import get_period_bucket, get_period_date_range, evaluate_quota_state
from app.saas.entitlements import resolve_entitlements
from app.core.config import settings


class SaaSRepository:
    """Repository handling multi-tenant database operations for SaaS Control Plane."""

    @staticmethod
    def get_or_create_assignment(
        db: Session,
        organization_id: str,
    ) -> OrganizationPlanAssignment:
        """Retrieves an organization's plan assignment, or automatically initializes the default plan."""
        assignment = db.query(OrganizationPlanAssignment).filter(
            OrganizationPlanAssignment.organization_id == organization_id
        ).first()

        if assignment:
            return assignment

        # Ensure seed plans exist
        seed_default_plans(db)

        default_code = settings.SAAS_DEFAULT_PLAN_CODE or "STARTER"
        plan = db.query(Plan).filter(Plan.code == default_code).first()
        if not plan:
            plan = db.query(Plan).filter(Plan.code == "STARTER").first()
            if not plan:
                plan = db.query(Plan).first()

        version = db.query(PlanVersion).filter(
            PlanVersion.plan_id == plan.id,
            PlanVersion.is_active == True,
        ).order_by(desc(PlanVersion.version)).first()

        now = datetime.now(timezone.utc)
        trial_days = settings.SAAS_DEFAULT_TRIAL_DAYS or 14
        trial_ends_at = now + timedelta(days=trial_days)

        assignment = OrganizationPlanAssignment(
            id=str(uuid.uuid4()),
            organization_id=organization_id,
            plan_id=plan.id,
            plan_version_id=version.id if version else None,
            status="ACTIVE",  # Active by default for seamless onboarding
            trial_starts_at=now,
            trial_ends_at=trial_ends_at,
            custom_quota_overrides={},
            custom_entitlement_overrides={},
            assigned_at=now,
        )
        db.add(assignment)
        db.commit()
        db.refresh(assignment)

        # Audit initial assignment
        SaaSRepository.log_audit_event(
            db=db,
            organization_id=organization_id,
            user_id=None,
            event_type="PLAN_ASSIGNED",
            action="INITIAL_ASSIGNMENT",
            details={"plan_code": plan.code, "status": "ACTIVE"},
        )

        return assignment

    @staticmethod
    def list_catalog_plans(db: Session) -> List[Tuple[Plan, PlanVersion]]:
        """Returns all active product plans with their current active version."""
        seed_default_plans(db)
        plans = db.query(Plan).filter(Plan.status == "ACTIVE").order_by(Plan.version).all()
        result: List[Tuple[Plan, PlanVersion]] = []
        for p in plans:
            ver = db.query(PlanVersion).filter(
                PlanVersion.plan_id == p.id,
                PlanVersion.is_active == True,
            ).order_by(desc(PlanVersion.version)).first()
            if ver:
                result.append((p, ver))
        return result

    @staticmethod
    def get_plan_by_code(db: Session, code: str) -> Optional[Tuple[Plan, PlanVersion]]:
        """Retrieves a plan and its latest active version by plan code."""
        code_upper = code.upper()
        plan = db.query(Plan).filter(Plan.code == code_upper).first()
        if not plan:
            seed_default_plans(db)
            plan = db.query(Plan).filter(Plan.code == code_upper).first()
        if not plan:
            return None
        ver = db.query(PlanVersion).filter(
            PlanVersion.plan_id == plan.id,
            PlanVersion.is_active == True,
        ).order_by(desc(PlanVersion.version)).first()
        return (plan, ver) if ver else None

    @staticmethod
    def get_resolved_plan_details(
        db: Session,
        organization_id: str,
    ) -> Dict[str, Any]:
        """Returns fully resolved plan, entitlements, and quota configs for an organization."""
        assignment = SaaSRepository.get_or_create_assignment(db, organization_id)
        plan = db.query(Plan).filter(Plan.id == assignment.plan_id).first()
        version = db.query(PlanVersion).filter(PlanVersion.id == assignment.plan_version_id).first() if assignment.plan_version_id else None

        if not version and plan:
            version = db.query(PlanVersion).filter(
                PlanVersion.plan_id == plan.id,
                PlanVersion.is_active == True,
            ).order_by(desc(PlanVersion.version)).first()

        base_entitlements = version.entitlements if version else {}
        base_quotas = version.quotas if version else {}

        resolved_entitlements = resolve_entitlements(base_entitlements, assignment.custom_entitlement_overrides)
        resolved_quotas = dict(base_quotas)
        if assignment.custom_quota_overrides and isinstance(assignment.custom_quota_overrides, dict):
            for k, v in assignment.custom_quota_overrides.items():
                if isinstance(v, dict) and k in resolved_quotas:
                    resolved_quotas[k] = {**resolved_quotas[k], **v}
                else:
                    resolved_quotas[k] = v

        return {
            "assignment": assignment,
            "plan": plan,
            "plan_version": version,
            "entitlements": resolved_entitlements,
            "quotas": resolved_quotas,
        }

    @staticmethod
    def get_usage_summary(
        db: Session,
        organization_id: str,
    ) -> Dict[str, Any]:
        """Returns comprehensive usage summary and quota meters across all metrics for an organization."""
        details = SaaSRepository.get_resolved_plan_details(db, organization_id)
        quotas_conf = details["quotas"]
        now = datetime.now(timezone.utc)

        meters: List[Dict[str, Any]] = []

        for quota_key, conf in quotas_conf.items():
            if isinstance(conf, dict):
                limit = float(conf.get("limit", -1))
                period = conf.get("period", "MONTHLY")
                enforcement = conf.get("enforcement", "BLOCK")
            elif isinstance(conf, (int, float)):
                limit = float(conf)
                period = "MONTHLY"
                enforcement = "BLOCK"
            else:
                continue

            period_bucket = get_period_bucket(period, now)
            start_date, end_date = get_period_date_range(period, now)

            # Aggregate usage
            used = db.query(func.coalesce(func.sum(UsageRecord.quantity), 0.0)).filter(
                UsageRecord.organization_id == organization_id,
                UsageRecord.metric == quota_key.upper(),
                UsageRecord.period_bucket == period_bucket,
            ).scalar() or 0.0

            state, remaining, pct = evaluate_quota_state(limit, float(used), enforcement)

            meters.append({
                "metric": quota_key,
                "limit": limit,
                "used": float(used),
                "remaining": remaining,
                "percentage_used": pct,
                "state": state,
                "period": period,
                "period_bucket": period_bucket,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "enforcement": enforcement,
            })

        return {
            "organization_id": organization_id,
            "plan_code": details["plan"].code if details["plan"] else "UNKNOWN",
            "plan_status": details["assignment"].status,
            "quota_meters": meters,
        }

    @staticmethod
    def log_audit_event(
        db: Session,
        organization_id: str,
        user_id: Optional[str],
        event_type: str,
        action: str,
        details: Dict[str, Any],
    ) -> SaaSAuditEvent:
        """Records an immutable SaaS audit trail event."""
        ev = SaaSAuditEvent(
            id=str(uuid.uuid4()),
            organization_id=organization_id,
            user_id=user_id,
            event_type=event_type.upper(),
            action=action.upper(),
            details=details,
            created_at=datetime.now(timezone.utc),
        )
        db.add(ev)
        db.flush()
        return ev

    @staticmethod
    def list_audit_events(
        db: Session,
        organization_id: str,
        limit: int = 50,
    ) -> List[SaaSAuditEvent]:
        """Lists SaaS audit events for an organization."""
        return db.query(SaaSAuditEvent).filter(
            SaaSAuditEvent.organization_id == organization_id
        ).order_by(desc(SaaSAuditEvent.created_at)).limit(min(100, max(1, limit))).all()
