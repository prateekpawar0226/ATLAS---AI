"""Tests for RBAC permissions, role hierarchies, anti-escalation, and owner protection."""

import pytest
from app.auth.permissions import Permission, Role, get_role_permissions, has_permission
from app.services.membership_service import membership_service
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.auth.password import password_hasher


def test_role_permission_mappings():
    """Verify explicit permission sets for OWNER, ADMIN, MEMBER, and VIEWER."""
    # OWNER has all permissions
    owner_perms = get_role_permissions("OWNER")
    assert Permission.ORGANIZATION_UPDATE.value in owner_perms
    assert Permission.MEMBER_INVITE.value in owner_perms
    assert Permission.REVIEW_APPROVE.value in owner_perms

    # ADMIN has management permissions
    admin_perms = get_role_permissions("ADMIN")
    assert Permission.EMPLOYEE_CREATE.value in admin_perms
    assert Permission.TASK_APPROVE.value in admin_perms
    assert Permission.DOCUMENT_UPLOAD.value in admin_perms

    # MEMBER has operational permissions
    member_perms = get_role_permissions("MEMBER")
    assert Permission.CONVERSATION_CREATE.value in member_perms
    assert Permission.TASK_EXECUTE.value in member_perms
    assert Permission.EMPLOYEE_CREATE.value not in member_perms  # Cannot create employees
    assert Permission.MEMBER_INVITE.value not in member_perms  # Cannot invite members

    # VIEWER has read-only permissions
    viewer_perms = get_role_permissions("VIEWER")
    assert Permission.CONVERSATION_VIEW.value in viewer_perms
    assert Permission.CONVERSATION_CREATE.value not in viewer_perms
    assert Permission.TASK_EXECUTE.value not in viewer_perms
    assert Permission.DOCUMENT_UPLOAD.value not in viewer_perms


def test_final_owner_demotion_protection(db_session):
    """Verify that the sole OWNER of an organization cannot be demoted."""
    owner = User(
        email="solo_owner@org.com",
        password_hash=password_hasher.hash_password("Pass123!"),
        display_name="Solo Owner",
        status="ACTIVE",
    )
    db_session.add(owner)
    db_session.flush()

    org = Organization(name="Solo Org", slug="solo-org", status="ACTIVE")
    db_session.add(org)
    db_session.flush()

    mem = Membership(organization_id=org.id, user_id=owner.id, role="OWNER", status="ACTIVE")
    db_session.add(mem)
    db_session.commit()

    with pytest.raises(ValueError, match="Cannot demote the final OWNER"):
        membership_service.update_member_role(
            db=db_session,
            org_id=org.id,
            requester_user_id=owner.id,
            target_user_id=owner.id,
            new_role="ADMIN",
        )


def test_final_owner_removal_protection(db_session):
    """Verify that the sole OWNER of an organization cannot be removed."""
    owner = User(
        email="solo_owner2@org.com",
        password_hash=password_hasher.hash_password("Pass123!"),
        display_name="Solo Owner 2",
        status="ACTIVE",
    )
    db_session.add(owner)
    db_session.flush()

    org = Organization(name="Solo Org 2", slug="solo-org-2", status="ACTIVE")
    db_session.add(org)
    db_session.flush()

    mem = Membership(organization_id=org.id, user_id=owner.id, role="OWNER", status="ACTIVE")
    db_session.add(mem)
    db_session.commit()

    with pytest.raises(ValueError, match="Cannot remove the final OWNER"):
        membership_service.remove_member(
            db=db_session,
            org_id=org.id,
            requester_user_id=owner.id,
            target_user_id=owner.id,
        )


def test_member_self_escalation_blocked(db_session):
    """Verify that a MEMBER cannot escalate their own role to ADMIN or OWNER."""
    owner = User(
        email="org_owner@org.com",
        password_hash=password_hasher.hash_password("Pass123!"),
        display_name="Org Owner",
        status="ACTIVE",
    )
    member = User(
        email="regular_member@org.com",
        password_hash=password_hasher.hash_password("Pass123!"),
        display_name="Regular Member",
        status="ACTIVE",
    )
    db_session.add_all([owner, member])
    db_session.flush()

    org = Organization(name="Escalation Org", slug="escalation-org", status="ACTIVE")
    db_session.add(org)
    db_session.flush()

    mem_owner = Membership(organization_id=org.id, user_id=owner.id, role="OWNER", status="ACTIVE")
    mem_reg = Membership(organization_id=org.id, user_id=member.id, role="MEMBER", status="ACTIVE")
    db_session.add_all([mem_owner, mem_reg])
    db_session.commit()

    with pytest.raises(ValueError, match="Permission denied"):
        membership_service.update_member_role(
            db=db_session,
            org_id=org.id,
            requester_user_id=member.id,
            target_user_id=member.id,
            new_role="ADMIN",
        )


def test_admin_cannot_demote_or_remove_owner(db_session):
    """Verify that an ADMIN cannot demote or remove an OWNER."""
    owner = User(
        email="owner3@org.com",
        password_hash=password_hasher.hash_password("Pass123!"),
        display_name="Owner 3",
        status="ACTIVE",
    )
    admin = User(
        email="admin3@org.com",
        password_hash=password_hasher.hash_password("Pass123!"),
        display_name="Admin 3",
        status="ACTIVE",
    )
    db_session.add_all([owner, admin])
    db_session.flush()

    org = Organization(name="Admin Org", slug="admin-org", status="ACTIVE")
    db_session.add(org)
    db_session.flush()

    mem_owner = Membership(organization_id=org.id, user_id=owner.id, role="OWNER", status="ACTIVE")
    mem_admin = Membership(organization_id=org.id, user_id=admin.id, role="ADMIN", status="ACTIVE")
    db_session.add_all([mem_owner, mem_admin])
    db_session.commit()

    # Admin attempts to demote Owner
    with pytest.raises(ValueError, match="ADMIN cannot modify an OWNER's role"):
        membership_service.update_member_role(
            db=db_session,
            org_id=org.id,
            requester_user_id=admin.id,
            target_user_id=owner.id,
            new_role="MEMBER",
        )

    # Admin attempts to remove Owner
    with pytest.raises(ValueError, match="ADMIN cannot remove an OWNER"):
        membership_service.remove_member(
            db=db_session,
            org_id=org.id,
            requester_user_id=admin.id,
            target_user_id=owner.id,
        )
