"""Callable system maintenance operations for scheduled background execution."""

from datetime import datetime, timezone
from typing import Dict, Any
from sqlalchemy.orm import Session
from app.models.refresh_token import RefreshToken
from app.models.guardrail import ReviewRequest
from app.models.saas import QuotaReservation
from app.core.backup import create_database_backup, prune_backups
from app.core.logging import logger


def cleanup_expired_refresh_tokens(db: Session) -> int:
    """Removes expired or revoked refresh tokens from database."""
    now = datetime.now(timezone.utc)
    deleted = db.query(RefreshToken).filter(
        (RefreshToken.expires_at < now) | (RefreshToken.revoked_at.isnot(None))
    ).delete(synchronize_session=False)
    db.commit()
    return deleted


def cleanup_expired_reviews(db: Session) -> int:
    """Marks expired review requests as EXPIRED."""
    now = datetime.now(timezone.utc)
    expired_count = db.query(ReviewRequest).filter(
        ReviewRequest.status == "PENDING",
        ReviewRequest.expires_at < now,
    ).update({"status": "EXPIRED"}, synchronize_session=False)
    db.commit()
    return expired_count


def cleanup_expired_quota_reservations(db: Session) -> int:
    """Marks expired pending quota reservations as EXPIRED."""
    now = datetime.now(timezone.utc)
    expired_res = db.query(QuotaReservation).filter(
        QuotaReservation.status == "RESERVED",
        QuotaReservation.expires_at < now,
    ).update({"status": "EXPIRED"}, synchronize_session=False)
    db.commit()
    return expired_res


def run_system_maintenance(db: Session) -> Dict[str, Any]:
    """Executes full operational maintenance cycle: token cleanup, review expiration, reservation prune, backup prune."""
    start_time = datetime.now(timezone.utc)

    tokens_pruned = cleanup_expired_refresh_tokens(db)
    reviews_expired = cleanup_expired_reviews(db)
    reservations_expired = cleanup_expired_quota_reservations(db)
    backup_prune_res = prune_backups()

    duration_ms = round((datetime.now(timezone.utc) - start_time).total_seconds() * 1000, 2)
    logger.info(
        "System maintenance completed in %sms. Tokens: %d, Reviews: %d, Reservations: %d",
        duration_ms, tokens_pruned, reviews_expired, reservations_expired
    )

    return {
        "status": "success",
        "duration_ms": duration_ms,
        "tokens_pruned": tokens_pruned,
        "reviews_expired": reviews_expired,
        "reservations_expired": reservations_expired,
        "backups_pruned": backup_prune_res.get("deleted_count", 0),
        "backups_preserved": backup_prune_res.get("preserved_count", 0),
        "timestamp": start_time.isoformat(),
    }
