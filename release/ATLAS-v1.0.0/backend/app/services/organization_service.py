"""Organization service managing tenant lifecycle and user access scopes."""

import re
import uuid
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.user import User


class OrganizationService:
    """Manages organization tenants, slugs, and access permissions."""

    @staticmethod
    def _slugify(text: str) -> str:
        slug = re.sub(r"[^\w\s-]", "", text).strip().lower()
        slug = re.sub(r"[-\s]+", "-", slug)
        return slug or f"org-{uuid.uuid4().hex[:8]}"

    @classmethod
    def create_organization(
        cls,
        db: Session,
        user_id: str,
        name: str,
        slug: Optional[str] = None,
    ) -> Organization:
        """Creates a new organization and establishes the creator as OWNER."""
        name = name.strip()
        if not name:
            raise ValueError("Organization name is required.")

        base_slug = cls._slugify(slug or name)
        unique_slug = base_slug
        suffix = 1
        while db.query(Organization).filter(Organization.slug == unique_slug).first():
            unique_slug = f"{base_slug}-{suffix}"
            suffix += 1

        org = Organization(
            name=name,
            slug=unique_slug,
            status="ACTIVE",
        )
        db.add(org)
        db.flush()

        # Add creator as OWNER
        membership = Membership(
            organization_id=org.id,
            user_id=user_id,
            role="OWNER",
            status="ACTIVE",
        )
        db.add(membership)
        db.commit()
        db.refresh(org)
        return org

    @classmethod
    def list_user_organizations(cls, db: Session, user_id: str) -> List[Organization]:
        """Returns all active organizations the user is a member of."""
        return (
            db.query(Organization)
            .join(Membership, Membership.organization_id == Organization.id)
            .filter(Membership.user_id == user_id, Membership.status == "ACTIVE")
            .order_by(Organization.created_at.asc())
            .all()
        )

    @classmethod
    def get_organization(cls, db: Session, org_id: str, user_id: Optional[str] = None) -> Organization:
        """Retrieves organization. If user_id provided, ensures user is an active member."""
        org = db.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            raise ValueError(f"Organization '{org_id}' not found.")

        if user_id:
            membership = (
                db.query(Membership)
                .filter(
                    Membership.organization_id == org_id,
                    Membership.user_id == user_id,
                    Membership.status == "ACTIVE",
                )
                .first()
            )
            if not membership:
                raise ValueError(f"Access denied to organization '{org_id}'.")

        return org

    @classmethod
    def update_organization(
        cls,
        db: Session,
        org_id: str,
        user_id: str,
        name: Optional[str] = None,
        status: Optional[str] = None,
    ) -> Organization:
        """Updates organization details (requires OWNER or ADMIN membership)."""
        membership = (
            db.query(Membership)
            .filter(
                Membership.organization_id == org_id,
                Membership.user_id == user_id,
                Membership.status == "ACTIVE",
            )
            .first()
        )
        if not membership or membership.role not in ("OWNER", "ADMIN"):
            raise ValueError("Permission denied: only OWNER or ADMIN can update organization settings.")

        org = db.query(Organization).filter(Organization.id == org_id).first()
        if not org:
            raise ValueError(f"Organization '{org_id}' not found.")

        if name:
            org.name = name.strip()
        if status and status in ("ACTIVE", "SUSPENDED", "ARCHIVED"):
            if membership.role != "OWNER" and status in ("SUSPENDED", "ARCHIVED"):
                raise ValueError("Only an OWNER can suspend or archive an organization.")
            org.status = status

        db.commit()
        db.refresh(org)
        return org


organization_service = OrganizationService()
