"""Privacy-preserving product analytics & activation metrics service."""

from typing import Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.employee import Employee
from app.models.task import Task
from app.models.document import Document
from app.models.connector import ConnectorConnection
from app.models.onboarding import OnboardingProgress, ProductMilestone


class ProductAnalyticsService:
    """Calculates privacy-preserving product activation metrics."""

    @classmethod
    def get_activation_metrics(
        cls,
        db: Session,
        organization_id: str,
    ) -> Dict[str, Any]:
        """Compute activation metrics for an organization without accessing raw customer message contents."""
        # 1. Onboarding progress
        onboarding = (
            db.query(OnboardingProgress)
            .filter(OnboardingProgress.organization_id == organization_id)
            .all()
        )
        total_onboarding = len(onboarding)
        completed_onboarding = sum(1 for o in onboarding if o.is_completed)
        onboarding_completion_rate = (
            round((completed_onboarding / total_onboarding) * 100, 1)
            if total_onboarding > 0
            else 100.0
        )

        # 2. Resource counts
        employee_count = db.query(Employee).filter(Employee.organization_id == organization_id).count()
        task_count = db.query(Task).filter(Task.organization_id == organization_id).count()
        completed_task_count = (
            db.query(Task)
            .filter(Task.organization_id == organization_id, Task.status == "COMPLETED")
            .count()
        )
        document_count = db.query(Document).filter(Document.organization_id == organization_id).count()
        connector_count = db.query(ConnectorConnection).filter(ConnectorConnection.organization_id == organization_id).count()

        # 3. Milestones
        milestones = (
            db.query(ProductMilestone)
            .filter(ProductMilestone.organization_id == organization_id)
            .all()
        )
        achieved_keys = [m.milestone_key for m in milestones]

        # 4. Activation status flags
        has_first_employee = employee_count > 0 or "FIRST_EMPLOYEE_CREATED" in achieved_keys
        has_first_knowledge = document_count > 0 or "FIRST_KNOWLEDGE_UPLOADED" in achieved_keys
        has_first_task = completed_task_count > 0 or "FIRST_TASK_EXECUTED" in achieved_keys
        has_first_connector = connector_count > 0

        # Activation Score (0 - 100)
        activation_score = 0.0
        if has_first_employee:
            activation_score += 30.0
        if has_first_knowledge:
            activation_score += 25.0
        if has_first_task:
            activation_score += 25.0
        if has_first_connector:
            activation_score += 20.0

        return {
            "organization_id": organization_id,
            "activation_score": activation_score,
            "onboarding_completion_rate": onboarding_completion_rate,
            "total_employees": employee_count,
            "total_tasks": task_count,
            "completed_tasks": completed_task_count,
            "total_documents": document_count,
            "active_connectors": connector_count,
            "milestones_achieved": achieved_keys,
            "features_activated": {
                "ai_employees": has_first_employee,
                "company_knowledge": has_first_knowledge,
                "autonomous_tasks": has_first_task,
                "enterprise_connectors": has_first_connector,
            },
            "privacy_guarantee": "Telemetry strictly aggregates metadata. Raw conversation messages and private documents are never logged.",
        }
