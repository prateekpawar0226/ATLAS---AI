"""Product Experience domain package."""

from app.experience.templates import (
    STARTER_EMPLOYEE_TEMPLATES,
    get_starter_template_by_key,
)
from app.experience.onboarding_service import OnboardingService
from app.experience.search_service import GlobalSearchService
from app.experience.demo_service import DemoWorkspaceService
from app.experience.notification_service import NotificationService
from app.experience.feature_flag_service import FeatureFlagService
from app.experience.analytics_service import ProductAnalyticsService

__all__ = [
    "STARTER_EMPLOYEE_TEMPLATES",
    "get_starter_template_by_key",
    "OnboardingService",
    "GlobalSearchService",
    "DemoWorkspaceService",
    "NotificationService",
    "FeatureFlagService",
    "ProductAnalyticsService",
]
