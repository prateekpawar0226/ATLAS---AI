"""Organization tenant and membership management endpoints."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.auth.dependencies import get_current_user
from app.db.session import get_db
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.user import User
from app.schemas.auth import (
    MembershipCreate,
    MembershipListResponse,
    MembershipResponse,
    MembershipUpdate,
    OrganizationCreate,
    OrganizationListResponse,
    OrganizationResponse,
    OrganizationUpdate,
)
from app.services.membership_service import membership_service
from app.services.organization_service import organization_service

router = APIRouter(prefix="/organizations", tags=["organizations"])


@router.get("", response_model=OrganizationListResponse)
def list_my_organizations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrganizationListResponse:
    """Lists all active organizations where current user has membership."""
    orgs = organization_service.list_user_organizations(db=db, user_id=current_user.id)
    items = []
    for org in orgs:
        mem = (
            db.query(Membership)
            .filter(Membership.organization_id == org.id, Membership.user_id == current_user.id)
            .first()
        )
        items.append(
            OrganizationResponse(
                id=org.id,
                name=org.name,
                slug=org.slug,
                status=org.status,
                created_at=org.created_at,
                updated_at=org.updated_at,
                role=mem.role if mem else None,
            )
        )
    return OrganizationListResponse(items=items, total=len(items))


@router.post("", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
def create_organization(
    payload: OrganizationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrganizationResponse:
    """Creates a new organization and assigns the current user as OWNER."""
    try:
        org = organization_service.create_organization(
            db=db,
            user_id=current_user.id,
            name=payload.name,
            slug=payload.slug,
        )
        return OrganizationResponse(
            id=org.id,
            name=org.name,
            slug=org.slug,
            status=org.status,
            created_at=org.created_at,
            updated_at=org.updated_at,
            role="OWNER",
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{id}", response_model=OrganizationResponse)
def get_organization(
    id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrganizationResponse:
    """Retrieves organization details (verifies membership)."""
    try:
        org = organization_service.get_organization(db=db, org_id=id, user_id=current_user.id)
        mem = (
            db.query(Membership)
            .filter(Membership.organization_id == org.id, Membership.user_id == current_user.id)
            .first()
        )
        return OrganizationResponse(
            id=org.id,
            name=org.name,
            slug=org.slug,
            status=org.status,
            created_at=org.created_at,
            updated_at=org.updated_at,
            role=mem.role if mem else None,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.patch("/{id}", response_model=OrganizationResponse)
def update_organization(
    id: str,
    payload: OrganizationUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrganizationResponse:
    """Updates organization name or status (requires OWNER or ADMIN)."""
    try:
        org = organization_service.update_organization(
            db=db,
            org_id=id,
            user_id=current_user.id,
            name=payload.name,
            status=payload.status,
        )
        mem = (
            db.query(Membership)
            .filter(Membership.organization_id == org.id, Membership.user_id == current_user.id)
            .first()
        )
        return OrganizationResponse(
            id=org.id,
            name=org.name,
            slug=org.slug,
            status=org.status,
            created_at=org.created_at,
            updated_at=org.updated_at,
            role=mem.role if mem else None,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))


# ──────────────────────────────────────────────────────────
# Membership Endpoints
# ──────────────────────────────────────────────────────────

@router.get("/{id}/members", response_model=MembershipListResponse)
def list_organization_members(
    id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MembershipListResponse:
    """Lists members of an organization."""
    try:
        members_data = membership_service.list_members(db=db, org_id=id, requester_user_id=current_user.id)
        items = [
            MembershipResponse(
                id=mem.id,
                organization_id=mem.organization_id,
                user_id=u.id,
                email=u.email,
                display_name=u.display_name,
                role=mem.role,
                status=mem.status,
                created_at=mem.created_at,
            )
            for mem, u in members_data
        ]
        return MembershipListResponse(items=items, total=len(items))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))


@router.post("/{id}/members", response_model=MembershipResponse, status_code=status.HTTP_201_CREATED)
def add_organization_member(
    id: str,
    payload: MembershipCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MembershipResponse:
    """Adds or invites a user to the organization by email (requires OWNER or ADMIN)."""
    try:
        mem, user = membership_service.add_member(
            db=db,
            org_id=id,
            requester_user_id=current_user.id,
            target_email=payload.email,
            role=payload.role,
        )
        return MembershipResponse(
            id=mem.id,
            organization_id=mem.organization_id,
            user_id=user.id,
            email=user.email,
            display_name=user.display_name,
            role=mem.role,
            status=mem.status,
            created_at=mem.created_at,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.patch("/{id}/members/{user_id}", response_model=MembershipResponse)
def update_member_role(
    id: str,
    user_id: str,
    payload: MembershipUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MembershipResponse:
    """Updates a member's role (enforces anti-escalation and final OWNER protection)."""
    try:
        mem = membership_service.update_member_role(
            db=db,
            org_id=id,
            requester_user_id=current_user.id,
            target_user_id=user_id,
            new_role=payload.role,
        )
        user = db.query(User).filter(User.id == user_id).first()
        return MembershipResponse(
            id=mem.id,
            organization_id=mem.organization_id,
            user_id=user.id if user else user_id,
            email=user.email if user else "",
            display_name=user.display_name if user else "",
            role=mem.role,
            status=mem.status,
            created_at=mem.created_at,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.delete("/{id}/members/{user_id}", status_code=status.HTTP_200_OK)
def remove_organization_member(
    id: str,
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    """Removes a member from the organization (enforces final OWNER protection)."""
    try:
        removed = membership_service.remove_member(
            db=db,
            org_id=id,
            requester_user_id=current_user.id,
            target_user_id=user_id,
        )
        return {"message": "Member removed successfully", "removed": removed}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
