"""Service layer orchestrating the SaaS Control Plane, Plan Assignments, Quotas, Usage, and Governance."""

from datetime import datetime, timezone
from typing import Dict, Any, List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.saas import (
    Plan,
    PlanVersion,
    OrganizationPlanAssignment,
    UsageRecord,
    QuotaReservation,
    SaaSAuditEvent,
)
from app.saas.exceptions import (
    PlanNotFoundError,
    FeatureNotEntitledError,
    OrganizationSuspendedError,
)
from app.saas.repository import SaaSRepository
from app.saas.entitlements import is_feature_entitled
from app.saas.enforcement import (
    enforce_quota,
    create_quota_reservation,
    commit_quota_reservation,
    release_quota_reservation,
)
from app.saas.usage import record_usage_event


class SaaSService:
    """Core domain service for SaaS Plan Assignment, Entitlements, Quotas, and Usage Accounting."""

    @staticmethod
    def get_organization_assignment(
        db: Session,
        organization_id: str,
    ) -> OrganizationPlanAssignment:
        """Retrieves or automatically initializes the plan assignment for an organization."""
        return SaaSRepository.get_or_create_assignment(db, organization_id)

    @staticmethod
    def list_catalog_plans(db: Session) -> List[Dict[str, Any]]:
        """Lists all product plans available in the catalog with their active entitlements and quotas."""
        pairs = SaaSRepository.list_catalog_plans(db)
        result: List[Dict[str, Any]] = []
        for plan, ver in pairs:
            result.append({
                "id": plan.id,
                "code": plan.code,
                "name": plan.name,
                "description": plan.description,
                "status": plan.status,
                "version": plan.version,
                "entitlements": ver.entitlements,
                "quotas": ver.quotas,
                "created_at": plan.created_at,
            })
        return result

    @staticmethod
    def get_resolved_entitlements(
        db: Session,
        organization_id: str,
    ) -> Dict[str, Any]:
        """Returns the active resolved capability entitlements for an organization."""
        details = SaaSRepository.get_resolved_plan_details(db, organization_id)
        return {
            "organization_id": organization_id,
            "plan_code": details["plan"].code if details["plan"] else "UNKNOWN",
            "entitlements": details["entitlements"],
        }

    @staticmethod
    def check_feature_entitled(
        db: Session,
        organization_id: str,
        feature_key: str,
    ) -> bool:
        """Returns True if the organization is entitled to use the specified capability/feature."""
        details = SaaSRepository.get_resolved_plan_details(db, organization_id)
        # If organization is suspended, active features are blocked
        if details["assignment"].status in ["SUSPENDED", "CANCELLED"]:
            return False
        return is_feature_entitled(details["entitlements"], feature_key)

    @staticmethod
    def require_feature(
        db: Session,
        organization_id: str,
        feature_key: str,
    ) -> None:
        """Raises FeatureNotEntitledError or OrganizationSuspendedError if feature is not accessible."""
        details = SaaSRepository.get_resolved_plan_details(db, organization_id)
        status = details["assignment"].status
        if status in ["SUSPENDED", "CANCELLED"]:
            raise OrganizationSuspendedError(status)

        plan_code = details["plan"].code if details["plan"] else "UNKNOWN"
        if not is_feature_entitled(details["entitlements"], feature_key):
            raise FeatureNotEntitledError(feature_key, plan_code)

    @staticmethod
    def get_quota_summary(
        db: Session,
        organization_id: str,
    ) -> Dict[str, Any]:
        """Returns the full quota and usage status breakdown for an organization."""
        return SaaSRepository.get_usage_summary(db, organization_id)

    @staticmethod
    def enforce_quota_limit(
        db: Session,
        organization_id: str,
        metric: str,
        requested_quantity: float = 1.0,
    ) -> Dict[str, Any]:
        """Checks and enforces quota limits. Raises QuotaExceededError or OrganizationSuspendedError if blocked."""
        details = SaaSRepository.get_resolved_plan_details(db, organization_id)
        status = details["assignment"].status
        if status in ["SUSPENDED", "CANCELLED"]:
            raise OrganizationSuspendedError(status)

        return enforce_quota(
            db=db,
            organization_id=organization_id,
            metric=metric,
            plan_quotas=details["quotas"],
            quota_overrides=details["assignment"].custom_quota_overrides,
            requested_quantity=requested_quantity,
        )

    @staticmethod
    def reserve_quota(
        db: Session,
        organization_id: str,
        metric: str,
        quantity: float = 1.0,
        reservation_key: Optional[str] = None,
        timeout_seconds: int = 60,
    ) -> QuotaReservation:
        """Creates a temporary QuotaReservation before starting an operation."""
        details = SaaSRepository.get_resolved_plan_details(db, organization_id)
        status = details["assignment"].status
        if status in ["SUSPENDED", "CANCELLED"]:
            raise OrganizationSuspendedError(status)

        return create_quota_reservation(
            db=db,
            organization_id=organization_id,
            metric=metric,
            quantity=quantity,
            plan_quotas=details["quotas"],
            quota_overrides=details["assignment"].custom_quota_overrides,
            reservation_key=reservation_key,
            timeout_seconds=timeout_seconds,
        )

    @staticmethod
    def commit_reservation(
        db: Session,
        organization_id: str,
        reservation_key: str,
        source: str = "SYSTEM",
        reference_id: Optional[str] = None,
        period: str = "MONTHLY",
    ) -> UsageRecord:
        """Commits a QuotaReservation, converting it to permanent consumed usage."""
        return commit_quota_reservation(
            db=db,
            organization_id=organization_id,
            reservation_key=reservation_key,
            source=source,
            reference_id=reference_id,
            period=period,
        )

    @staticmethod
    def release_reservation(
        db: Session,
        organization_id: str,
        reservation_key: str,
    ) -> bool:
        """Releases an uncommitted QuotaReservation."""
        return release_quota_reservation(
            db=db,
            organization_id=organization_id,
            reservation_key=reservation_key,
        )

    @staticmethod
    def record_usage(
        db: Session,
        organization_id: str,
        metric: str,
        quantity: float = 1.0,
        source: str = "SYSTEM",
        period: str = "MONTHLY",
        reference_id: Optional[str] = None,
        usage_event_key: Optional[str] = None,
        occurred_at: Optional[datetime] = None,
    ) -> UsageRecord:
        """Idempotently records consumed usage."""
        return record_usage_event(
            db=db,
            organization_id=organization_id,
            metric=metric,
            quantity=quantity,
            source=source,
            period=period,
            reference_id=reference_id,
            usage_event_key=usage_event_key,
            occurred_at=occurred_at,
        )

    @staticmethod
    def assign_plan(
        db: Session,
        organization_id: str,
        plan_code: str,
        status: str = "ACTIVE",
        user_id: Optional[str] = None,
    ) -> OrganizationPlanAssignment:
        """Assigns or updates an organization's plan tier."""
        plan_tuple = SaaSRepository.get_plan_by_code(db, plan_code)
        if not plan_tuple:
            raise PlanNotFoundError(plan_code)

        plan, version = plan_tuple
        assignment = SaaSRepository.get_or_create_assignment(db, organization_id)
        old_plan_id = assignment.plan_id
        old_status = assignment.status

        assignment.plan_id = plan.id
        assignment.plan_version_id = version.id
        assignment.status = status.upper()
        assignment.updated_at = datetime.now(timezone.utc)

        db.flush()

        SaaSRepository.log_audit_event(
            db=db,
            organization_id=organization_id,
            user_id=user_id,
            event_type="PLAN_ASSIGNED",
            action="PLAN_CHANGE",
            details={
                "old_plan_id": old_plan_id,
                "new_plan_code": plan.code,
                "new_plan_id": plan.id,
                "old_status": old_status,
                "new_status": assignment.status,
            },
        )
        db.commit()
        db.refresh(assignment)
        return assignment

    @staticmethod
    def set_overrides(
        db: Session,
        organization_id: str,
        quota_overrides: Optional[Dict[str, Any]] = None,
        entitlement_overrides: Optional[Dict[str, Any]] = None,
        user_id: Optional[str] = None,
    ) -> OrganizationPlanAssignment:
        """Sets custom organization-level quota or entitlement overrides."""
        assignment = SaaSRepository.get_or_create_assignment(db, organization_id)

        if quota_overrides is not None:
            assignment.custom_quota_overrides = quota_overrides
        if entitlement_overrides is not None:
            assignment.custom_entitlement_overrides = entitlement_overrides

        assignment.updated_at = datetime.now(timezone.utc)
        db.flush()

        SaaSRepository.log_audit_event(
            db=db,
            organization_id=organization_id,
            user_id=user_id,
            event_type="QUOTA_OVERRIDDEN",
            action="SET_OVERRIDES",
            details={
                "quota_overrides": quota_overrides,
                "entitlement_overrides": entitlement_overrides,
            },
        )
        db.commit()
        db.refresh(assignment)
        return assignment

    @staticmethod
    def update_assignment_status(
        db: Session,
        organization_id: str,
        status: str,
        user_id: Optional[str] = None,
    ) -> OrganizationPlanAssignment:
        """Updates the organization's plan status (e.g. SUSPENDED, ACTIVE, GRACE)."""
        assignment = SaaSRepository.get_or_create_assignment(db, organization_id)
        old_status = assignment.status
        assignment.status = status.upper()
        assignment.updated_at = datetime.now(timezone.utc)
        db.flush()

        SaaSRepository.log_audit_event(
            db=db,
            organization_id=organization_id,
            user_id=user_id,
            event_type="STATUS_CHANGED",
            action="UPDATE_STATUS",
            details={"old_status": old_status, "new_status": assignment.status},
        )
        db.commit()
        db.refresh(assignment)
        return assignment
