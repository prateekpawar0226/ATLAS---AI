"""Authentication endpoints for user registration, login, token rotation, and logout."""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.auth.dependencies import get_current_user
from app.auth.rate_limiter import auth_rate_limiter
from app.auth.tokens import InvalidTokenError, TokenExpiredError
from app.core.config import settings
from app.core.logging import logger
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import (
    AuthTokenResponse,
    TokenRefreshRequest,
    UserLoginRequest,
    UserProfileResponse,
    UserRegisterRequest,
)
from app.services.auth_service import auth_service

router = APIRouter(prefix="/auth", tags=["auth"])


def _check_rate_limit(request: Request, endpoint_tag: str) -> None:
    """Enforces rate limiting on sensitive auth endpoints based on client IP."""
    client_ip = request.client.host if request.client else "unknown"
    key = f"{endpoint_tag}:{client_ip}"
    allowed, attempts, retry_after = auth_rate_limiter.is_allowed(key)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Please try again in {retry_after} seconds.",
            headers={"Retry-After": str(retry_after)},
        )


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register_user(
    request: Request,
    payload: UserRegisterRequest,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    """Registers a new user, automatically provisions their initial workspace/organization as OWNER, and issues JWT tokens."""
    _check_rate_limit(request, "register")
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")

    try:
        user, org, access_token, refresh_token = auth_service.register(
            db=db,
            email=payload.email,
            password=payload.password,
            display_name=payload.display_name,
            org_name=payload.organization_name,
            org_slug=payload.organization_slug,
            ip_address=client_ip,
            user_agent=user_agent,
        )
        return AuthTokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user.id,
            organization_id=org.id,
            role="OWNER",
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/guest", response_model=AuthTokenResponse)
def login_as_guest(
    request: Request,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    """Provisions an instant zero-credential guest session with access to pre-configured AI Employees."""
    _check_rate_limit(request, "guest")
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")

    try:
        user, org, access_token, refresh_token = auth_service.guest_login(
            db=db,
            ip_address=client_ip,
            user_agent=user_agent,
        )
        return AuthTokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user.id,
            organization_id=org.id,
            role="MEMBER",
            requires_2fa=False,
        )
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.post("/login", response_model=AuthTokenResponse)
def login_user(
    request: Request,
    payload: UserLoginRequest,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    """Authenticates user with email, password, and optional 2-step verification code."""
    _check_rate_limit(request, "login")
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")

    try:
        user, primary_org, access_token, refresh_token, requires_2fa, two_factor_token, message = auth_service.login(
            db=db,
            email=payload.email,
            password=payload.password,
            ip_address=client_ip,
            user_agent=user_agent,
            two_factor_code=payload.two_factor_code,
            two_factor_token=payload.two_factor_token,
        )

        if requires_2fa:
            return AuthTokenResponse(
                requires_2fa=True,
                two_factor_token=two_factor_token,
                message=message or "2-Step verification required. Enter your 6-digit security PIN.",
                access_token="",
                refresh_token="",
                expires_in=0,
                user_id=user.id if user else "",
                organization_id=primary_org.id if primary_org else None,
                role="OWNER",
            )

        return AuthTokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id=user.id if user else "",
            organization_id=primary_org.id if primary_org else None,
            role="OWNER" if (user and (user.email in ["owner@atlas.com", "prateek@atlas(owner).com", "prateek@atlas.com"])) else "MEMBER",
            requires_2fa=False,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    except Exception as e:
        logger.exception("Login processing failure: %s", e)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/refresh", response_model=AuthTokenResponse)
def refresh_session(
    request: Request,
    payload: TokenRefreshRequest,
    db: Session = Depends(get_db),
) -> AuthTokenResponse:
    """Rotates refresh token and issues a fresh short-lived access token."""
    _check_rate_limit(request, "refresh")
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")

    try:
        new_access, new_refresh = auth_service.refresh_session(
            db=db,
            refresh_token=payload.refresh_token,
            ip_address=client_ip,
            user_agent=user_agent,
        )
        return AuthTokenResponse(
            access_token=new_access,
            refresh_token=new_refresh,
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            user_id="session",
        )
    except (InvalidTokenError, TokenExpiredError, ValueError) as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))


@router.post("/logout", status_code=status.HTTP_200_OK)
def logout_user(
    request: Request,
    payload: TokenRefreshRequest,
    db: Session = Depends(get_db),
) -> dict:
    """Revokes the refresh token, terminating the active session."""
    client_ip = request.client.host if request.client else None
    revoked = auth_service.logout(db=db, refresh_token=payload.refresh_token, ip_address=client_ip)
    return {"message": "Logged out successfully", "revoked": revoked}


@router.get("/me", response_model=UserProfileResponse)
def get_auth_me(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserProfileResponse:
    """Returns the authenticated user's profile and active organization memberships."""
    data = auth_service.get_me(db=db, user_id=current_user.id)
    return UserProfileResponse(**data)
