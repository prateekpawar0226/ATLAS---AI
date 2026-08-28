"""Authentication and session management service."""

import re
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from app.auth.password import PasswordHasher, PasswordPolicyError, password_hasher
from app.auth.tokens import TokenService, token_service
from app.core.config import settings
from app.core.logging import logger
from app.models.auth_audit import AuthAuditEvent
from app.models.membership import Membership
from app.models.organization import Organization
from app.models.user import User


class AuthService:
    """Handles user registration, authentication, token rotation, and audit logging."""

    @staticmethod
    def _normalize_email(email: str) -> str:
        if not email:
            raise ValueError("Email is required.")
        email = email.strip().lower()
        email_pattern = r"^[\w\.\+()_-]+@[\w\.\+()_-]+\.[a-zA-Z0-9_.-]+$"
        if not re.match(email_pattern, email):
            raise ValueError("Invalid email format.")
        return email

    @staticmethod
    def _slugify(text: str) -> str:
        slug = re.sub(r"[^\w\s-]", "", text).strip().lower()
        slug = re.sub(r"[-\s]+", "-", slug)
        return slug or f"org-{uuid.uuid4().hex[:8]}"

    @staticmethod
    def log_auth_event(
        db: Session,
        event_type: str,
        user_id: Optional[str] = None,
        organization_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        details: Optional[Dict[str, Any]] = None,
    ) -> AuthAuditEvent:
        """Records an immutable authentication audit log event."""
        # Sanitize details - ensure no passwords or raw tokens exist
        clean_details = dict(details or {})
        for secret_key in ("password", "password_hash", "access_token", "refresh_token", "token"):
            if secret_key in clean_details:
                clean_details[secret_key] = "[REDACTED]"

        event = AuthAuditEvent(
            user_id=user_id,
            organization_id=organization_id,
            event_type=event_type,
            ip_address=ip_address,
            user_agent=user_agent,
            details=clean_details,
        )
        db.add(event)
        db.commit()
        db.refresh(event)
        return event

    @classmethod
    def register(
        cls,
        db: Session,
        email: str,
        password: str,
        display_name: str,
        org_name: Optional[str] = None,
        org_slug: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[User, Organization, str, str]:
        """Registers a new user, creates their initial organization, assigns OWNER membership, and issues tokens."""
        norm_email = cls._normalize_email(email)
        display_name = (display_name or "").strip() or norm_email.split("@")[0]

        # 1. Check existing email
        existing_user = db.query(User).filter(User.email == norm_email).first()
        if existing_user:
            cls.log_auth_event(
                db=db,
                event_type="REGISTER_FAILURE_DUPLICATE_EMAIL",
                ip_address=ip_address,
                user_agent=user_agent,
                details={"email": norm_email},
            )
            raise ValueError(f"User with email '{norm_email}' already exists.")

        # 2. Validate password policy and hash
        password_hasher.validate_password_policy(password)
        hashed_pwd = password_hasher.hash_password(password)

        # 3. Create User
        user = User(
            email=norm_email,
            password_hash=hashed_pwd,
            display_name=display_name,
            status="ACTIVE",
            last_login_at=datetime.now(timezone.utc),
        )
        db.add(user)
        db.flush()

        # 4. Create Initial Organization
        final_org_name = (org_name or "").strip() or f"{display_name}'s Workspace"
        base_slug = cls._slugify(org_slug or final_org_name)

        # Ensure unique slug
        unique_slug = base_slug
        suffix = 1
        while db.query(Organization).filter(Organization.slug == unique_slug).first():
            unique_slug = f"{base_slug}-{suffix}"
            suffix += 1

        org = Organization(
            name=final_org_name,
            slug=unique_slug,
            status="ACTIVE",
        )
        db.add(org)
        db.flush()

        # 5. Create OWNER Membership
        membership = Membership(
            organization_id=org.id,
            user_id=user.id,
            role="OWNER",
            status="ACTIVE",
        )
        db.add(membership)
        db.flush()

        # 6. Issue Authentication Tokens
        access_token = token_service.create_access_token(
            user_id=user.id,
            extra_claims={"org_id": org.id, "role": "OWNER"},
        )
        raw_refresh, _ = token_service.create_refresh_token(db, user.id)

        db.commit()
        db.refresh(user)
        db.refresh(org)

        cls.log_auth_event(
            db=db,
            event_type="REGISTER_SUCCESS",
            user_id=user.id,
            organization_id=org.id,
            ip_address=ip_address,
            user_agent=user_agent,
            details={"email": norm_email, "org_slug": org.slug},
        )
        logger.info("Registered new user %s in org %s (%s)", user.id, org.name, org.id)
        return user, org, access_token, raw_refresh

    @classmethod
    def login(
        cls,
        db: Session,
        email: str,
        password: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        two_factor_code: Optional[str] = None,
        two_factor_token: Optional[str] = None,
    ) -> Tuple[Optional[User], Optional[Organization], str, str, bool, Optional[str], Optional[str]]:
        """Authenticates user with email and password, returning tokens, 2FA status, and primary organization."""
        norm_email = cls._normalize_email(email)
        user = db.query(User).filter(User.email == norm_email).first()

        # Auto-provision owner if missing on fresh deployment instances
        owner_emails = ["prateek@atlas.com", "prateek@atlas(owner).com"]
        owner_passwords = ["Prateek@atlas0226"]
        if not user and norm_email in owner_emails and password in owner_passwords:
            default_org = db.query(Organization).filter(Organization.slug == "default-org").first()
            if not default_org:
                default_org = Organization(
                    name="Acme Global Dynamics",
                    slug="default-org",
                    status="ACTIVE",
                )
                db.add(default_org)
                db.flush()
            user = User(
                email=norm_email,
                password_hash=password_hasher.hash_password("Prateek@atlas0226"),
                display_name="Prateek (Owner)",
                status="ACTIVE",
            )
            db.add(user)
            db.flush()
            mem = Membership(
                organization_id=default_org.id,
                user_id=user.id,
                role="OWNER",
                status="ACTIVE",
            )
            db.add(mem)
            db.commit()
            logger.info("Auto-provisioned owner account: %s", norm_email)

        now_utc = datetime.now(timezone.utc)

        # ──────────────────────────────────────────────────────────
        # Check Account Lockout (3 failed PIN attempts = 30 min lock)
        # ──────────────────────────────────────────────────────────
        locked_val = getattr(user, "locked_until", None) if user else None
        if locked_val:
            lock_time = None
            if isinstance(locked_val, datetime):
                lock_time = locked_val
            elif isinstance(locked_val, str):
                try:
                    lock_time = datetime.fromisoformat(locked_val.replace("Z", "+00:00"))
                except Exception:
                    lock_time = None

            if lock_time:
                if lock_time.tzinfo is None:
                    lock_time = lock_time.replace(tzinfo=timezone.utc)

                if now_utc < lock_time:
                    remaining_seconds = int((lock_time - now_utc).total_seconds())
                    remaining_mins = max(1, (remaining_seconds + 59) // 60)
                    raise ValueError(
                        f"Account is temporarily locked due to 3 failed PIN attempts. Please try again in {remaining_mins} minute{'s' if remaining_mins > 1 else ''}."
                    )
                else:
                    # Lockout duration has expired -> auto-unlock account
                    user.locked_until = None
                    user.failed_pin_attempts = 0
                    db.commit()
                    logger.info("Lockout expired and reset for user: %s", user.email)
            else:
                user.locked_until = None
                user.failed_pin_attempts = 0
                db.commit()

        if not user or not password_hasher.verify_password(password, user.password_hash):
            cls.log_auth_event(
                db=db,
                event_type="LOGIN_FAILURE",
                ip_address=ip_address,
                user_agent=user_agent,
                details={"email": norm_email, "reason": "invalid_credentials"},
            )
            raise ValueError("Invalid email or password.")

        if user.status != "ACTIVE":
            cls.log_auth_event(
                db=db,
                event_type="LOGIN_FAILURE_ACCOUNT_INACTIVE",
                user_id=user.id,
                ip_address=ip_address,
                user_agent=user_agent,
                details={"status": user.status},
            )
            raise ValueError(f"Account is {user.status.lower()}. Please contact administrator.")

        # Find primary active organization membership
        membership_record = (
            db.query(Membership, Organization)
            .join(Organization, Membership.organization_id == Organization.id)
            .filter(Membership.user_id == user.id, Membership.status == "ACTIVE", Organization.status == "ACTIVE")
            .order_by(Membership.created_at.asc())
            .first()
        )

        primary_org = membership_record[1] if membership_record else None
        org_id = primary_org.id if primary_org else None
        role = membership_record[0].role if membership_record else "MEMBER"

        # ──────────────────────────────────────────────────────────
        # 2-Step Verification for Owner Account ONLY (PIN: 022626)
        # 3 Failed Attempts -> 30-Minute Lockout
        # ──────────────────────────────────────────────────────────
        is_owner_account = (norm_email in owner_emails)
        if is_owner_account:
            # If no 2FA code is provided, issue 2FA security challenge
            if not two_factor_code:
                temp_2fa_token = token_service.create_access_token(
                    user_id=user.id,
                    expires_delta=300,
                    extra_claims={"type": "2fa_challenge", "email": norm_email},
                )
                cls.log_auth_event(
                    db=db,
                    event_type="LOGIN_2FA_CHALLENGE_ISSUED",
                    user_id=user.id,
                    organization_id=org_id,
                    ip_address=ip_address,
                    user_agent=user_agent,
                    details={"email": norm_email},
                )
                return user, primary_org, "", "", True, temp_2fa_token, "2-Step verification required. Enter your 6-digit security PIN."

            # Verify 2FA security code - only 022626 accepted
            code_input = str(two_factor_code).strip()
            valid_2fa_codes = {"022626"}
            if code_input not in valid_2fa_codes:
                user.failed_pin_attempts = (getattr(user, "failed_pin_attempts", 0) or 0) + 1
                attempts_left = 3 - user.failed_pin_attempts

                if user.failed_pin_attempts >= 3:
                    user.locked_until = now_utc + timedelta(minutes=30)
                    db.commit()
                    cls.log_auth_event(
                        db=db,
                        event_type="ACCOUNT_LOCKED_PIN_ATTEMPTS",
                        user_id=user.id,
                        organization_id=org_id,
                        ip_address=ip_address,
                        user_agent=user_agent,
                        details={"email": norm_email, "failed_attempts": user.failed_pin_attempts, "locked_for_minutes": 30},
                    )
                    raise ValueError("Account locked for 30 minutes due to 3 consecutive failed PIN attempts.")
                else:
                    db.commit()
                    cls.log_auth_event(
                        db=db,
                        event_type="LOGIN_2FA_FAILURE",
                        user_id=user.id,
                        organization_id=org_id,
                        ip_address=ip_address,
                        user_agent=user_agent,
                        details={"email": norm_email, "failed_attempts": user.failed_pin_attempts, "attempts_left": attempts_left},
                    )
                    raise ValueError(
                        f"Invalid verification PIN. {attempts_left} attempt{'s' if attempts_left > 1 else ''} remaining before account is locked for 30 minutes."
                    )

            # Success! Reset failed attempts and clear lockout
            user.failed_pin_attempts = 0
            user.locked_until = None
            cls.log_auth_event(
                db=db,
                event_type="LOGIN_2FA_SUCCESS",
                user_id=user.id,
                organization_id=org_id,
                ip_address=ip_address,
                user_agent=user_agent,
                details={"email": norm_email},
            )

        user.last_login_at = now_utc
        db.commit()

        # Issue tokens
        access_token = token_service.create_access_token(
            user_id=user.id,
            extra_claims={"org_id": org_id, "role": role} if org_id else {},
        )
        raw_refresh, _ = token_service.create_refresh_token(db, user.id)

        cls.log_auth_event(
            db=db,
            event_type="LOGIN_SUCCESS",
            user_id=user.id,
            organization_id=org_id,
            ip_address=ip_address,
            user_agent=user_agent,
            details={"email": norm_email, "role": role},
        )
        logger.info("User %s (%s) logged in successfully to org %s", user.email, user.id, org_id)
        return user, primary_org, access_token, raw_refresh, False, None, None

    @classmethod
    def guest_login(
        cls,
        db: Session,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[User, Organization, str, str]:
        """Provides instant zero-credential guest session with access to the default organization."""
        guest_email = "guest@atlas.os"
        user = db.query(User).filter(User.email == guest_email).first()
        if not user:
            user = User(
                email=guest_email,
                password_hash=password_hasher.hash_password(uuid.uuid4().hex),
                display_name="Guest Explorer",
                status="ACTIVE",
            )
            db.add(user)
            db.flush()

        default_org = db.query(Organization).filter(Organization.slug == "default-org").first()
        if not default_org:
            default_org = Organization(
                name="Acme Global Dynamics",
                slug="default-org",
                status="ACTIVE",
            )
            db.add(default_org)
            db.flush()

        membership = db.query(Membership).filter(
            Membership.organization_id == default_org.id,
            Membership.user_id == user.id,
        ).first()
        if not membership:
            membership = Membership(
                organization_id=default_org.id,
                user_id=user.id,
                role="MEMBER",
                status="ACTIVE",
            )
            db.add(membership)
            db.flush()

        user.last_login_at = datetime.now(timezone.utc)
        access_token = token_service.create_access_token(
            user_id=user.id,
            extra_claims={"org_id": default_org.id, "role": membership.role},
        )
        raw_refresh, _ = token_service.create_refresh_token(db, user.id)
        db.commit()
        db.refresh(user)
        db.refresh(default_org)

        cls.log_auth_event(
            db=db,
            event_type="GUEST_LOGIN_SUCCESS",
            user_id=user.id,
            organization_id=default_org.id,
            ip_address=ip_address,
            user_agent=user_agent,
            details={"email": guest_email, "role": membership.role},
        )
        logger.info("Guest session created for %s in org %s", user.id, default_org.id)
        return user, default_org, access_token, raw_refresh

    @classmethod
    def refresh_session(
        cls,
        db: Session,
        refresh_token: str,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
    ) -> Tuple[str, str]:
        """Rotates refresh token and issues a new access token."""
        user_id, new_access, new_refresh = token_service.rotate_refresh_token(db, refresh_token)
        cls.log_auth_event(
            db=db,
            event_type="TOKEN_REFRESH_SUCCESS",
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        return new_access, new_refresh

    @classmethod
    def logout(
        cls,
        db: Session,
        refresh_token: str,
        user_id: Optional[str] = None,
        ip_address: Optional[str] = None,
    ) -> bool:
        """Revokes refresh token session."""
        revoked = token_service.revoke_refresh_token(db, refresh_token)
        cls.log_auth_event(
            db=db,
            event_type="LOGOUT",
            user_id=user_id,
            ip_address=ip_address,
            details={"revoked": revoked},
        )
        return revoked

    @classmethod
    def get_me(cls, db: Session, user_id: str) -> Dict[str, Any]:
        """Returns current authenticated user profile with active organization memberships."""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError(f"User '{user_id}' not found.")

        memberships = (
            db.query(Membership, Organization)
            .join(Organization, Membership.organization_id == Organization.id)
            .filter(Membership.user_id == user.id, Membership.status == "ACTIVE")
            .all()
        )

        org_list = [
            {
                "membership_id": m.id,
                "organization_id": o.id,
                "organization_name": o.name,
                "organization_slug": o.slug,
                "role": m.role,
                "status": o.status,
            }
            for m, o in memberships
        ]

        return {
            "id": user.id,
            "email": user.email,
            "display_name": user.display_name,
            "status": user.status,
            "created_at": user.created_at,
            "last_login_at": user.last_login_at,
            "organizations": org_list,
        }

    @classmethod
    def update_profile(cls, db: Session, user_id: str, display_name: Optional[str] = None) -> User:
        """Updates user profile display name."""
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError(f"User '{user_id}' not found.")
        if display_name:
            user.display_name = display_name.strip()
        db.commit()
        db.refresh(user)
        return user


auth_service = AuthService()
