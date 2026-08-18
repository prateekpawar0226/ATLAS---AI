"""Server-authoritative feature flag service."""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.feature_flag import FeatureFlag

DEFAULT_FEATURE_FLAGS = [
    {
        "key": "experimental_3d_canvas",
        "name": "3D Canvas Particle Background",
        "description": "Enables interactive canvas particles on landing page and dashboard hero.",
        "is_enabled": True,
        "is_global": True,
        "rollout_percentage": 100,
    },
    {
        "key": "guided_product_tour",
        "name": "Interactive Guided Product Tour",
        "description": "Displays step-by-step spotlight onboarding tours for new users.",
        "is_enabled": True,
        "is_global": True,
        "rollout_percentage": 100,
    },
    {
        "key": "advanced_task_planner_ui",
        "name": "Visual Workflow Task Graph",
        "description": "Visual DAG representation of multi-step task execution plans.",
        "is_enabled": True,
        "is_global": True,
        "rollout_percentage": 100,
    },
    {
        "key": "enterprise_connectors_beta",
        "name": "Enterprise Connectors Beta",
        "description": "Grants early access to upcoming third-party business connectors.",
        "is_enabled": False,
        "is_global": False,
        "rollout_percentage": 0,
    },
]


class FeatureFlagService:
    """Evaluates server-authoritative feature flags."""

    @classmethod
    def seed_default_flags(cls, db: Session) -> None:
        """Idempotently seed default feature flags."""
        for flag_def in DEFAULT_FEATURE_FLAGS:
            existing = db.query(FeatureFlag).filter(FeatureFlag.key == flag_def["key"]).first()
            if not existing:
                flag = FeatureFlag(
                    key=flag_def["key"],
                    name=flag_def["name"],
                    description=flag_def["description"],
                    is_enabled=flag_def["is_enabled"],
                    is_global=flag_def["is_global"],
                    target_org_ids=[],
                    rollout_percentage=flag_def["rollout_percentage"],
                )
                db.add(flag)
        db.commit()

    @classmethod
    def get_flags_for_organization(
        cls,
        db: Session,
        organization_id: Optional[str] = None,
    ) -> Dict[str, bool]:
        """Return active flag state map for given tenant."""
        cls.seed_default_flags(db)
        flags = db.query(FeatureFlag).all()
        result = {}
        for f in flags:
            if not f.is_enabled:
                result[f.key] = False
            elif f.is_global:
                result[f.key] = True
            elif organization_id and organization_id in (f.target_org_ids or []):
                result[f.key] = True
            else:
                result[f.key] = False
        return result
