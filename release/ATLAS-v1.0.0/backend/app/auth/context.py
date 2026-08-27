"""OrganizationContext encapsulating validated tenant identity and granted permissions for a request."""

from dataclasses import dataclass, field
from typing import Optional, Set
from app.auth.permissions import Permission, Role, has_permission


@dataclass
class OrganizationContext:
    """Security context resolving authenticated user, active tenant, membership, and permissions."""
    user_id: str
    organization_id: str
    membership_id: str
    role: str
    permissions: Set[str] = field(default_factory=set)
    organization_slug: Optional[str] = None
    organization_name: Optional[str] = None

    def can(self, permission: str) -> bool:
        """Checks if the active context has the specified permission."""
        if isinstance(permission, Permission):
            permission = permission.value
        return permission in self.permissions

    @property
    def is_owner(self) -> bool:
        return self.role == Role.OWNER.value

    @property
    def is_admin_or_owner(self) -> bool:
        return self.role in (Role.OWNER.value, Role.ADMIN.value)
