"""Membership service managing user roles, invitations, and owner protection within organizations."""

from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.auth.permissions import Role
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.user import User


class MembershipService:
    """Manages organization members, roles, and ensures owner safety rules."""

    @classmethod
    def list_members(cls, db: Session, org_id: str, requester_user_id: Optional[str] = None) -> List[Tuple[Membership, User]]:
        """Lists members with user profile details for an organization."""
        if requester_user_id:
            req_mem = (
                db.query(Membership)
                .filter(
                    Membership.organization_id == org_id,
                    Membership.user_id == requester_user_id,
                    Membership.status == "ACTIVE",
                )
                .first()
            )
            if not req_mem:
                raise ValueError(f"Access denied to organization '{org_id}'.")

        return (
            db.query(Membership, User)
            .join(User, Membership.user_id == User.id)
            .filter(Membership.organization_id == org_id, Membership.status != "REMOVED")
            .order_by(Membership.created_at.asc())
            .all()
        )

    @classmethod
    def add_member(
        cls,
        db: Session,
        org_id: str,
        requester_user_id: str,
        target_email: str,
        role: str = "MEMBER",
    ) -> Tuple[Membership, User]:
        """Adds or invites an existing user to an organization."""
        role = role.upper()
        if role not in (Role.OWNER.value, Role.ADMIN.value, Role.MEMBER.value, Role.VIEWER.value):
            raise ValueError(f"Invalid membership role '{role}'.")

        # Verify requester permissions
        req_mem = (
            db.query(Membership)
            .filter(
                Membership.organization_id == org_id,
                Membership.user_id == requester_user_id,
                Membership.status == "ACTIVE",
            )
            .first()
        )
        if not req_mem or req_mem.role not in (Role.OWNER.value, Role.ADMIN.value):
            raise ValueError("Permission denied: only OWNER or ADMIN can add organization members.")

        # ADMIN cannot add/appoint an OWNER
        if req_mem.role == Role.ADMIN.value and role == Role.OWNER.value:
            raise ValueError("Permission denied: only an OWNER can assign OWNER role.")

        norm_email = target_email.strip().lower()
        target_user = db.query(User).filter(User.email == norm_email).first()

        if not target_user:
            # For Phase 9, if user does not exist, create a stub account for immediate team collaboration
            target_user = User(
                email=norm_email,
                password_hash="unusable_invite_placeholder",
                display_name=norm_email.split("@")[0],
                status="ACTIVE",
            )
            db.add(target_user)
            db.flush()

        existing_membership = (
            db.query(Membership)
            .filter(
                Membership.organization_id == org_id,
                Membership.user_id == target_user.id,
            )
            .first()
        )

        if existing_membership:
            if existing_membership.status == "ACTIVE":
                raise ValueError(f"User '{norm_email}' is already an active member of this organization.")
            # Reactivate
            existing_membership.status = "ACTIVE"
            existing_membership.role = role
            db.commit()
            db.refresh(existing_membership)
            return existing_membership, target_user

        new_membership = Membership(
            organization_id=org_id,
            user_id=target_user.id,
            role=role,
            status="ACTIVE",
        )
        db.add(new_membership)
        db.commit()
        db.refresh(new_membership)
        return new_membership, target_user

    @classmethod
    def update_member_role(
        cls,
        db: Session,
        org_id: str,
        requester_user_id: str,
        target_user_id: str,
        new_role: str,
    ) -> Membership:
        """Updates a member's role while enforcing owner protection and anti-escalation policies."""
        new_role = new_role.upper()
        if new_role not in (Role.OWNER.value, Role.ADMIN.value, Role.MEMBER.value, Role.VIEWER.value):
            raise ValueError(f"Invalid membership role '{new_role}'.")

        # 1. Requester check
        req_mem = (
            db.query(Membership)
            .filter(
                Membership.organization_id == org_id,
                Membership.user_id == requester_user_id,
                Membership.status == "ACTIVE",
            )
            .first()
        )
        if not req_mem or req_mem.role not in (Role.OWNER.value, Role.ADMIN.value):
            raise ValueError("Permission denied: only OWNER or ADMIN can modify member roles.")

        # 2. Self-escalation check (user cannot elevate their own role)
        if requester_user_id == target_user_id and req_mem.role != Role.OWNER.value and new_role in (Role.OWNER.value, Role.ADMIN.value):
            raise ValueError("Unauthorized role escalation: members cannot escalate their own role.")

        # 3. Non-owner cannot appoint or modify an OWNER
        if req_mem.role != Role.OWNER.value and new_role == Role.OWNER.value:
            raise ValueError("Permission denied: only an OWNER can promote users to OWNER.")

        target_mem = (
            db.query(Membership)
            .filter(
                Membership.organization_id == org_id,
                Membership.user_id == target_user_id,
                Membership.status == "ACTIVE",
            )
            .first()
        )
        if not target_mem:
            raise ValueError(f"Member '{target_user_id}' not found in organization.")

        if target_mem.role == Role.OWNER.value and req_mem.role != Role.OWNER.value:
            raise ValueError("Permission denied: ADMIN cannot modify an OWNER's role.")

        # 4. Final OWNER protection
        if target_mem.role == Role.OWNER.value and new_role != Role.OWNER.value:
            owner_count = (
                db.query(Membership)
                .filter(
                    Membership.organization_id == org_id,
                    Membership.role == Role.OWNER.value,
                    Membership.status == "ACTIVE",
                )
                .count()
            )
            if owner_count <= 1:
                raise ValueError("Cannot demote the final OWNER of the organization. Transfer ownership first.")

        target_mem.role = new_role
        db.commit()
        db.refresh(target_mem)
        return target_mem

    @classmethod
    def remove_member(
        cls,
        db: Session,
        org_id: str,
        requester_user_id: str,
        target_user_id: str,
    ) -> bool:
        """Removes a user from the organization with final owner protection."""
        req_mem = (
            db.query(Membership)
            .filter(
                Membership.organization_id == org_id,
                Membership.user_id == requester_user_id,
                Membership.status == "ACTIVE",
            )
            .first()
        )
        is_self_leaving = requester_user_id == target_user_id

        if not is_self_leaving and (not req_mem or req_mem.role not in (Role.OWNER.value, Role.ADMIN.value)):
            raise ValueError("Permission denied: only OWNER or ADMIN can remove members.")

        target_mem = (
            db.query(Membership)
            .filter(
                Membership.organization_id == org_id,
                Membership.user_id == target_user_id,
                Membership.status == "ACTIVE",
            )
            .first()
        )
        if not target_mem:
            raise ValueError(f"Member '{target_user_id}' not found in organization.")

        if not is_self_leaving and target_mem.role == Role.OWNER.value and req_mem.role != Role.OWNER.value:
            raise ValueError("Permission denied: ADMIN cannot remove an OWNER.")

        # Final OWNER protection
        if target_mem.role == Role.OWNER.value:
            owner_count = (
                db.query(Membership)
                .filter(
                    Membership.organization_id == org_id,
                    Membership.role == Role.OWNER.value,
                    Membership.status == "ACTIVE",
                )
                .count()
            )
            if owner_count <= 1:
                raise ValueError("Cannot remove the final OWNER of the organization.")

        target_mem.status = "REMOVED"
        db.commit()
        return True


membership_service = MembershipService()
