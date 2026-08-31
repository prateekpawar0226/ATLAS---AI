"""Pydantic schemas for authentication, users, organizations, and memberships."""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, ConfigDict, Field


# ──────────────────────────────────────────────────────────
# Authentication Schemas
# ──────────────────────────────────────────────────────────

EMAIL_REGEX = r"^[\w\.\+()_-]+@[\w\.\+()_-]+\.[a-zA-Z0-9_.-]+$"


class UserRegisterRequest(BaseModel):
    """Payload for registering a new user and bootstrap organization."""
    email: str = Field(..., pattern=EMAIL_REGEX)
    password: str = Field(..., min_length=8, max_length=128)
    display_name: str = Field(..., min_length=1, max_length=100)
    organization_name: Optional[str] = Field(None, max_length=100)
    organization_slug: Optional[str] = Field(None, max_length=100)


class UserLoginRequest(BaseModel):
    """Payload for authenticating user credentials with optional 2FA code."""
    email: str = Field(..., pattern=EMAIL_REGEX)
    password: str = Field(..., min_length=1)
    two_factor_code: Optional[str] = Field(None, max_length=10)
    two_factor_token: Optional[str] = Field(None)


class TokenRefreshRequest(BaseModel):
    """Payload for rotating refresh token session."""
    refresh_token: str = Field(..., min_length=10)


class AuthTokenResponse(BaseModel):
    """Token response returned upon successful authentication or 2-step verification challenge."""
    access_token: str = ""
    refresh_token: str = ""
    token_type: str = "Bearer"
    expires_in: int = 3600
    user_id: str = ""
    organization_id: Optional[str] = None
    role: Optional[str] = None
    requires_2fa: bool = False
    two_factor_token: Optional[str] = None
    message: Optional[str] = None


# ──────────────────────────────────────────────────────────
# User Profile Schemas
# ──────────────────────────────────────────────────────────

class OrganizationMembershipSummary(BaseModel):
    """Summary of user's membership within an organization."""
    membership_id: str
    organization_id: str
    organization_name: str
    organization_slug: str
    role: str
    status: str


class UserProfileResponse(BaseModel):
    """Sanitized user identity and organization memberships (never contains passwords)."""
    id: str
    email: str
    display_name: str
    status: str
    created_at: datetime
    last_login_at: Optional[datetime] = None
    organizations: List[OrganizationMembershipSummary] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class UserProfileUpdateRequest(BaseModel):
    """Payload for updating user profile settings."""
    display_name: Optional[str] = Field(None, min_length=1, max_length=100)


# ──────────────────────────────────────────────────────────
# Organization Schemas
# ──────────────────────────────────────────────────────────

class OrganizationCreate(BaseModel):
    """Payload for creating a new organization."""
    name: str = Field(..., min_length=1, max_length=100)
    slug: Optional[str] = Field(None, max_length=100)


class OrganizationUpdate(BaseModel):
    """Payload for modifying organization details."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    status: Optional[str] = Field(None, pattern="^(ACTIVE|SUSPENDED|ARCHIVED)$")


class OrganizationResponse(BaseModel):
    """Organization tenant representation."""
    id: str
    name: str
    slug: str
    status: str
    created_at: datetime
    updated_at: datetime
    role: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class OrganizationListResponse(BaseModel):
    """List of organizations."""
    items: List[OrganizationResponse]
    total: int


# ──────────────────────────────────────────────────────────
# Membership Schemas
# ──────────────────────────────────────────────────────────

class MembershipCreate(BaseModel):
    """Payload for adding or inviting a user to an organization."""
    email: str = Field(..., pattern=EMAIL_REGEX)
    role: str = Field(default="MEMBER", pattern="^(OWNER|ADMIN|MEMBER|VIEWER)$")


class MembershipUpdate(BaseModel):
    """Payload for updating a member's role."""
    role: str = Field(..., pattern="^(OWNER|ADMIN|MEMBER|VIEWER)$")


class MembershipResponse(BaseModel):
    """Organization member representation."""
    id: str
    organization_id: str
    user_id: str
    email: str
    display_name: str
    role: str
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MembershipListResponse(BaseModel):
    """List of members in an organization."""
    items: List[MembershipResponse]
    total: int
