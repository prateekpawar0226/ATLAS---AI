"""Data retention policies and automatic lifecycle pruning."""

from typing import Dict, Optional
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.models.privacy import PrivacySetting
from app.models.conversation import Conversation
from app.models.memory import Memory
from app.models.insight import AnalyticsDailySnapshot


def apply_retention_policies(
    db: Session,
    organization_id: Optional[str] = None,
) -> Dict[str, int]:
    """Applies technical retention policies to soft-delete or prune expired customer data."""
    now = datetime.now(timezone.utc)
    results = {
        "conversations_pruned": 0,
        "memories_pruned": 0,
        "analytics_snapshots_pruned": 0,
    }

    settings_query = db.query(PrivacySetting)
    if organization_id:
        settings_query = settings_query.filter(PrivacySetting.organization_id == organization_id)

    org_settings = settings_query.all()

    for s in org_settings:
        org_id = s.organization_id

        # 1. Conversations Retention
        if s.conversation_retention_days > 0:
            cutoff = now - timedelta(days=s.conversation_retention_days)
            expired_convs = db.query(Conversation).filter(
                Conversation.organization_id == org_id,
                Conversation.updated_at < cutoff,
            ).all()
            for c in expired_convs:
                db.delete(c)
                results["conversations_pruned"] += 1

        # 2. Memories Retention (Soft delete)
        if s.memory_retention_days > 0:
            cutoff = now - timedelta(days=s.memory_retention_days)
            expired_mems = db.query(Memory).filter(
                Memory.organization_id == org_id,
                Memory.created_at < cutoff,
                Memory.status == "ACTIVE",
            ).all()
            for m in expired_mems:
                m.status = "DELETED"
                m.deleted_at = now
                results["memories_pruned"] += 1

        # 3. Analytics Snapshots Retention
        if s.audit_retention_days > 0:
            cutoff = now - timedelta(days=s.audit_retention_days)
            expired_snaps = db.query(AnalyticsDailySnapshot).filter(
                AnalyticsDailySnapshot.organization_id == org_id,
                AnalyticsDailySnapshot.created_at < cutoff,
            ).all()
            for snap in expired_snaps:
                db.delete(snap)
                results["analytics_snapshots_pruned"] += 1

    db.commit()
    return results
