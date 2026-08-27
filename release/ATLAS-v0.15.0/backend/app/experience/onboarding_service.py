"""Onboarding progression and state management service."""

from datetime import datetime, timezone
from typing import Dict, Any, Optional
from sqlalchemy.orm import Session
from app.models.onboarding import OnboardingProgress, ProductMilestone


class OnboardingService:
    """Manages the 10-step customer onboarding flow and milestone persistence."""

    TOTAL_STEPS = 10

    @classmethod
    def get_or_create_progress(
        cls,
        db: Session,
        user_id: str,
        organization_id: str,
    ) -> OnboardingProgress:
        """Get or initialize the user's onboarding progress record."""
        progress = (
            db.query(OnboardingProgress)
            .filter(
                OnboardingProgress.user_id == user_id,
                OnboardingProgress.organization_id == organization_id,
            )
            .first()
        )
        if not progress:
            progress = OnboardingProgress(
                user_id=user_id,
                organization_id=organization_id,
                current_step=1,
                completed_steps=[],
                selected_use_case=None,
                is_completed=False,
                progress_data={},
            )
            db.add(progress)
            db.commit()
            db.refresh(progress)
        return progress

    @classmethod
    def save_step_progress(
        cls,
        db: Session,
        user_id: str,
        organization_id: str,
        step_number: int,
        step_data: Optional[Dict[str, Any]] = None,
        use_case: Optional[str] = None,
    ) -> OnboardingProgress:
        """Save progress for a specific step and advance if valid."""
        progress = cls.get_or_create_progress(db, user_id, organization_id)

        completed = list(progress.completed_steps or [])
        if step_number not in completed:
            completed.append(step_number)
            progress.completed_steps = sorted(completed)

        if use_case:
            progress.selected_use_case = use_case

        data = dict(progress.progress_data or {})
        if step_data:
            data.update(step_data)
        progress.progress_data = data

        # Advance current step if next step within bounds
        next_step = max(step_number + 1, progress.current_step)
        if next_step <= cls.TOTAL_STEPS:
            progress.current_step = next_step
        else:
            progress.current_step = cls.TOTAL_STEPS

        if step_number >= cls.TOTAL_STEPS or len(completed) >= cls.TOTAL_STEPS:
            progress.is_completed = True
            progress.completed_at = datetime.now(timezone.utc)
            cls.record_milestone(db, organization_id, "ONBOARDING_COMPLETED", {"user_id": user_id})

        db.commit()
        db.refresh(progress)
        return progress

    @classmethod
    def skip_step(
        cls,
        db: Session,
        user_id: str,
        organization_id: str,
        step_number: int,
    ) -> OnboardingProgress:
        """Allow skipping a non-mandatory onboarding step."""
        progress = cls.get_or_create_progress(db, user_id, organization_id)
        next_step = min(step_number + 1, cls.TOTAL_STEPS)
        progress.current_step = next_step
        db.commit()
        db.refresh(progress)
        return progress

    @classmethod
    def complete_onboarding(
        cls,
        db: Session,
        user_id: str,
        organization_id: str,
    ) -> OnboardingProgress:
        """Explicitly mark onboarding as complete."""
        progress = cls.get_or_create_progress(db, user_id, organization_id)
        progress.is_completed = True
        progress.current_step = cls.TOTAL_STEPS
        progress.completed_at = datetime.now(timezone.utc)
        cls.record_milestone(db, organization_id, "ONBOARDING_COMPLETED", {"user_id": user_id})
        db.commit()
        db.refresh(progress)
        return progress

    @classmethod
    def record_milestone(
        cls,
        db: Session,
        organization_id: str,
        milestone_key: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> ProductMilestone:
        """Record an organization activation milestone (idempotent for unique key per org)."""
        existing = (
            db.query(ProductMilestone)
            .filter(
                ProductMilestone.organization_id == organization_id,
                ProductMilestone.milestone_key == milestone_key,
            )
            .first()
        )
        if existing:
            return existing

        milestone = ProductMilestone(
            organization_id=organization_id,
            milestone_key=milestone_key,
            metadata_json=metadata or {},
        )
        db.add(milestone)
        db.commit()
        db.refresh(milestone)
        return milestone
