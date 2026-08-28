from fastapi import APIRouter
from app.api.v1.endpoints import (
    health,
    auth,
    users,
    organizations,
    employees,
    conversations,
    knowledge,
    tools,
    evaluation,
    observability,
    memories,
    tasks,
    guardrails,
    reviews,
    connectors,
    analytics,
    saas,
    security,
    privacy,
    onboarding,
    search,
    notifications,
    preferences,
    support,
    feature_flags,
    demo,
    product_analytics,
    release,
    billing,
    gateway_keys,
    swarm,
    schedules,
    admin_testing,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["Health"])
api_router.include_router(auth.router, tags=["Auth"])
api_router.include_router(users.router, tags=["Users"])
api_router.include_router(organizations.router, tags=["Organizations"])
api_router.include_router(employees.router, prefix="/employees", tags=["Employees"])
api_router.include_router(conversations.router, prefix="/conversations", tags=["Conversations"])
api_router.include_router(knowledge.router, tags=["Knowledge"])
api_router.include_router(tools.router, prefix="/tools", tags=["Tools"])
api_router.include_router(evaluation.router, tags=["Evaluations"])
api_router.include_router(observability.router, tags=["Observability"])
api_router.include_router(memories.router, tags=["Memories"])
api_router.include_router(tasks.router, tags=["Tasks"])
api_router.include_router(guardrails.router, tags=["Guardrails"])
api_router.include_router(reviews.router, tags=["Reviews"])
api_router.include_router(connectors.router, tags=["Connectors"])
api_router.include_router(analytics.router, tags=["Analytics & Organizational Intelligence"])
api_router.include_router(saas.router, tags=["SaaS Control Plane & Quotas"])
api_router.include_router(security.router, prefix="/security", tags=["Security & Compliance"])
api_router.include_router(privacy.router, prefix="/privacy", tags=["Privacy & Data Governance"])
api_router.include_router(onboarding.router, prefix="/onboarding", tags=["Onboarding & Templates"])
api_router.include_router(search.router, prefix="/search", tags=["Global Search"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["Notifications"])
api_router.include_router(preferences.router, prefix="/preferences", tags=["User Preferences"])
api_router.include_router(support.router, prefix="/support", tags=["Support & Feedback"])
api_router.include_router(feature_flags.router, prefix="/feature-flags", tags=["Feature Flags"])
api_router.include_router(demo.router, prefix="/demo", tags=["Demo Mode"])
api_router.include_router(product_analytics.router, prefix="/product-analytics", tags=["Product Analytics"])
api_router.include_router(release.router, tags=["Release & Readiness"])
api_router.include_router(billing.router, tags=["Billing & Subscriptions"])
api_router.include_router(gateway_keys.router, prefix="/gateway/keys", tags=["AI Gateway & Key Pool"])
api_router.include_router(swarm.router, prefix="/swarm", tags=["Multi-Agent Swarm Collaboration"])
api_router.include_router(schedules.router, prefix="/schedules", tags=["Autonomous Task Schedules"])
api_router.include_router(admin_testing.router, tags=["Admin & Test Studio"])
