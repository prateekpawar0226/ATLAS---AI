"""FastAPI dependency providers for authentication, tenant context, and RBAC authorization."""

from typing import Callable, Optional
from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from app.auth.context import OrganizationContext
from app.auth.permissions import Permission, Role, get_role_permissions
from app.auth.tokens import InvalidTokenError, TokenExpiredError, token_service
from app.core.config import settings
from app.db.session import get_db
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.user import User

security_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    auth: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Extracts and verifies Bearer access token, resolving the authenticated User."""
    if not auth or not auth.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication credentials. Please provide a Bearer access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = token_service.verify_access_token(auth.credentials)
    except TokenExpiredError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token has expired. Please refresh your session.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authentication token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account associated with this token not found.",
        )

    if user.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"User account is {user.status.lower()}. Access denied.",
        )

    return user


def get_optional_current_user(
    auth: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: Session = Depends(get_db),
) -> Optional[User]:
    """Resolves authenticated user if valid token present, otherwise returns None."""
    if not auth or not auth.credentials:
        return None
    try:
        return get_current_user(auth, db)
    except Exception:
        return None


def get_current_org_context(
    current_user: User = Depends(get_current_user),
    x_organization_id: Optional[str] = Header(None, alias="X-Organization-Id"),
    db: Session = Depends(get_db),
) -> OrganizationContext:
    """Resolves authenticated user's active membership and granted permissions for the target organization."""
    query = (
        db.query(Membership, Organization)
        .join(Organization, Membership.organization_id == Organization.id)
        .filter(Membership.user_id == current_user.id, Membership.status == "ACTIVE")
    )

    if x_organization_id:
        membership_record = query.filter(Membership.organization_id == x_organization_id).first()
        if not membership_record:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: you are not an active member of this organization.",
            )
    else:
        # Resolve user's primary/first active organization membership
        membership_record = query.order_by(Membership.created_at.asc()).first()
        if not membership_record:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied: user does not belong to any active organization.",
            )

    membership, org = membership_record

    if org.status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Organization '{org.name}' is currently {org.status.lower()}. Access prohibited.",
        )

    permissions = get_role_permissions(membership.role)

    return OrganizationContext(
        user_id=current_user.id,
        organization_id=org.id,
        membership_id=membership.id,
        role=membership.role,
        permissions=permissions,
        organization_slug=org.slug,
        organization_name=org.name,
    )


def require_permission(permission: str) -> Callable[[OrganizationContext], OrganizationContext]:
    """Dependency factory requiring a granular permission on the active organization context."""
    perm_val = permission.value if isinstance(permission, Permission) else permission

    def _dependency(context: OrganizationContext = Depends(get_current_org_context)) -> OrganizationContext:
        if not context.can(perm_val):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: operation requires '{perm_val}' permission in this organization.",
            )
        return context

    return _dependency


def require_role(min_role: str) -> Callable[[OrganizationContext], OrganizationContext]:
    """Dependency factory requiring a minimum role in the role hierarchy."""
    hierarchy = {
        Role.VIEWER.value: 1,
        Role.MEMBER.value: 2,
        Role.ADMIN.value: 3,
        Role.OWNER.value: 4,
    }
    required_level = hierarchy.get(min_role.upper(), 99)

    def _dependency(context: OrganizationContext = Depends(get_current_org_context)) -> OrganizationContext:
        user_level = hierarchy.get(context.role.upper(), 0)
        if user_level < required_level:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: operation requires minimum role '{min_role}'.",
            )
        return context

    return _dependency
