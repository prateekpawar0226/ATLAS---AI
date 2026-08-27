"""RBAC roles and granular permission definitions for multi-tenant authorization."""

from enum import Enum
from typing import Dict, Set


class Role(str, Enum):
    """Organization membership roles."""
    OWNER = "OWNER"
    ADMIN = "ADMIN"
    MEMBER = "MEMBER"
    VIEWER = "VIEWER"


class Permission(str, Enum):
    """Granular operational permissions."""
    # Organization Management
    ORGANIZATION_VIEW = "ORGANIZATION_VIEW"
    ORGANIZATION_UPDATE = "ORGANIZATION_UPDATE"
    ORGANIZATION_DELETE = "ORGANIZATION_DELETE"

    # Member Management
    MEMBER_VIEW = "MEMBER_VIEW"
    MEMBER_INVITE = "MEMBER_INVITE"
    MEMBER_UPDATE = "MEMBER_UPDATE"
    MEMBER_REMOVE = "MEMBER_REMOVE"

    # AI Employee Management
    EMPLOYEE_VIEW = "EMPLOYEE_VIEW"
    EMPLOYEE_CREATE = "EMPLOYEE_CREATE"
    EMPLOYEE_UPDATE = "EMPLOYEE_UPDATE"
    EMPLOYEE_ARCHIVE = "EMPLOYEE_ARCHIVE"

    # Conversations & Chat
    CONVERSATION_VIEW = "CONVERSATION_VIEW"
    CONVERSATION_CREATE = "CONVERSATION_CREATE"

    # Memory Operations
    MEMORY_VIEW = "MEMORY_VIEW"
    MEMORY_CREATE = "MEMORY_CREATE"
    MEMORY_UPDATE = "MEMORY_UPDATE"
    MEMORY_DELETE = "MEMORY_DELETE"

    # Task & Workflow Orchestration
    TASK_VIEW = "TASK_VIEW"
    TASK_CREATE = "TASK_CREATE"
    TASK_EXECUTE = "TASK_EXECUTE"
    TASK_CANCEL = "TASK_CANCEL"
    TASK_APPROVE = "TASK_APPROVE"

    # Knowledge & Documents
    DOCUMENT_VIEW = "DOCUMENT_VIEW"
    DOCUMENT_UPLOAD = "DOCUMENT_UPLOAD"
    DOCUMENT_DELETE = "DOCUMENT_DELETE"

    # Safety & Review Queue
    SAFETY_VIEW = "SAFETY_VIEW"
    REVIEW_APPROVE = "REVIEW_APPROVE"
    REVIEW_REJECT = "REVIEW_REJECT"

    # Organizational Intelligence & Analytics (Phase 11)
    ANALYTICS_VIEW = "ANALYTICS_VIEW"
    ANALYTICS_VIEW_EMPLOYEES = "ANALYTICS_VIEW_EMPLOYEES"
    ANALYTICS_VIEW_WORKFLOWS = "ANALYTICS_VIEW_WORKFLOWS"
    ANALYTICS_VIEW_TOOLS = "ANALYTICS_VIEW_TOOLS"
    ANALYTICS_VIEW_CONNECTORS = "ANALYTICS_VIEW_CONNECTORS"
    ANALYTICS_VIEW_SAFETY = "ANALYTICS_VIEW_SAFETY"
    ANALYTICS_VIEW_SECURITY = "ANALYTICS_VIEW_SECURITY"
    ANALYTICS_VIEW_MEMORY = "ANALYTICS_VIEW_MEMORY"
    ANALYTICS_VIEW_USAGE = "ANALYTICS_VIEW_USAGE"
    ANALYTICS_VIEW_RELIABILITY = "ANALYTICS_VIEW_RELIABILITY"
    ANALYTICS_EXPORT = "ANALYTICS_EXPORT"
    INSIGHT_MANAGE = "INSIGHT_MANAGE"

    # SaaS Control Plane & Usage Governance (Phase 12)
    SAAS_VIEW_PLAN = "SAAS_VIEW_PLAN"
    SAAS_VIEW_USAGE = "SAAS_VIEW_USAGE"
    SAAS_MANAGE_PLAN = "SAAS_MANAGE_PLAN"
    SAAS_MANAGE_QUOTAS = "SAAS_MANAGE_QUOTAS"
    SAAS_MANAGE_TRIAL = "SAAS_MANAGE_TRIAL"
    SAAS_PLATFORM_ADMIN = "SAAS_PLATFORM_ADMIN"

    # Security, Privacy & Compliance Readiness (Phase 14)
    SECURITY_VIEW_POSTURE = "SECURITY_VIEW_POSTURE"
    SECURITY_MANAGE_INCIDENTS = "SECURITY_MANAGE_INCIDENTS"
    SECURITY_MANAGE_CONTROLS = "SECURITY_MANAGE_CONTROLS"
    SECURITY_MANAGE_REVIEWS = "SECURITY_MANAGE_REVIEWS"
    PRIVACY_VIEW_SETTINGS = "PRIVACY_VIEW_SETTINGS"
    PRIVACY_MANAGE_SETTINGS = "PRIVACY_MANAGE_SETTINGS"
    PRIVACY_REQUEST_EXPORT = "PRIVACY_REQUEST_EXPORT"
    PRIVACY_REQUEST_DELETION = "PRIVACY_REQUEST_DELETION"


# Explicit Role-to-Permissions Mapping
ROLE_PERMISSIONS: Dict[str, Set[str]] = {
    Role.OWNER.value: {p.value for p in Permission if p != Permission.SAAS_PLATFORM_ADMIN} | {Permission.SAAS_MANAGE_QUOTAS.value},
    Role.ADMIN.value: {
        # Security & Privacy
        Permission.SECURITY_VIEW_POSTURE.value,
        Permission.SECURITY_MANAGE_INCIDENTS.value,
        Permission.SECURITY_MANAGE_CONTROLS.value,
        Permission.SECURITY_MANAGE_REVIEWS.value,
        Permission.PRIVACY_VIEW_SETTINGS.value,
        Permission.PRIVACY_MANAGE_SETTINGS.value,
        # Organization
        Permission.ORGANIZATION_VIEW.value,
        Permission.ORGANIZATION_UPDATE.value,
        # Members (cannot remove/demote owner)
        Permission.MEMBER_VIEW.value,
        Permission.MEMBER_INVITE.value,
        Permission.MEMBER_UPDATE.value,
        Permission.MEMBER_REMOVE.value,
        # Employees
        Permission.EMPLOYEE_VIEW.value,
        Permission.EMPLOYEE_CREATE.value,
        Permission.EMPLOYEE_UPDATE.value,
        Permission.EMPLOYEE_ARCHIVE.value,
        # Conversations
        Permission.CONVERSATION_VIEW.value,
        Permission.CONVERSATION_CREATE.value,
        # Memories
        Permission.MEMORY_VIEW.value,
        Permission.MEMORY_CREATE.value,
        Permission.MEMORY_UPDATE.value,
        Permission.MEMORY_DELETE.value,
        # Tasks & Approvals
        Permission.TASK_VIEW.value,
        Permission.TASK_CREATE.value,
        Permission.TASK_EXECUTE.value,
        Permission.TASK_CANCEL.value,
        Permission.TASK_APPROVE.value,
        # Documents
        Permission.DOCUMENT_VIEW.value,
        Permission.DOCUMENT_UPLOAD.value,
        Permission.DOCUMENT_DELETE.value,
        # Safety & Reviews
        Permission.SAFETY_VIEW.value,
        Permission.REVIEW_APPROVE.value,
        Permission.REVIEW_REJECT.value,
        # Analytics & Insights
        Permission.ANALYTICS_VIEW.value,
        Permission.ANALYTICS_VIEW_EMPLOYEES.value,
        Permission.ANALYTICS_VIEW_WORKFLOWS.value,
        Permission.ANALYTICS_VIEW_TOOLS.value,
        Permission.ANALYTICS_VIEW_CONNECTORS.value,
        Permission.ANALYTICS_VIEW_SAFETY.value,
        Permission.ANALYTICS_VIEW_SECURITY.value,
        Permission.ANALYTICS_VIEW_MEMORY.value,
        Permission.ANALYTICS_VIEW_USAGE.value,
        Permission.ANALYTICS_VIEW_RELIABILITY.value,
        Permission.ANALYTICS_EXPORT.value,
        Permission.INSIGHT_MANAGE.value,
        # SaaS Control Plane
        Permission.SAAS_VIEW_PLAN.value,
        Permission.SAAS_VIEW_USAGE.value,
        Permission.SAAS_MANAGE_PLAN.value,
        Permission.SAAS_MANAGE_TRIAL.value,
    },
    Role.MEMBER.value: {
        # Organization & Members (View only)
        Permission.ORGANIZATION_VIEW.value,
        Permission.MEMBER_VIEW.value,
        # Employees (View only)
        Permission.EMPLOYEE_VIEW.value,
        # Conversations
        Permission.CONVERSATION_VIEW.value,
        Permission.CONVERSATION_CREATE.value,
        # Memories (Personal scoped)
        Permission.MEMORY_VIEW.value,
        Permission.MEMORY_CREATE.value,
        Permission.MEMORY_UPDATE.value,
        # Tasks
        Permission.TASK_VIEW.value,
        Permission.TASK_CREATE.value,
        Permission.TASK_EXECUTE.value,
        # Documents (View & Upload)
        Permission.DOCUMENT_VIEW.value,
        Permission.DOCUMENT_UPLOAD.value,
        # Safety (View only)
        Permission.SAFETY_VIEW.value,
        # Analytics
        Permission.ANALYTICS_VIEW.value,
        Permission.ANALYTICS_VIEW_EMPLOYEES.value,
        Permission.ANALYTICS_VIEW_WORKFLOWS.value,
        Permission.ANALYTICS_VIEW_TOOLS.value,
        Permission.ANALYTICS_VIEW_CONNECTORS.value,
        Permission.ANALYTICS_VIEW_MEMORY.value,
        Permission.ANALYTICS_VIEW_RELIABILITY.value,
        Permission.ANALYTICS_EXPORT.value,
        # Security & Privacy (View only)
        Permission.SECURITY_VIEW_POSTURE.value,
        Permission.PRIVACY_VIEW_SETTINGS.value,
        # SaaS Control Plane
        Permission.SAAS_VIEW_PLAN.value,
        Permission.SAAS_VIEW_USAGE.value,
    },
    Role.VIEWER.value: {
        Permission.ORGANIZATION_VIEW.value,
        Permission.MEMBER_VIEW.value,
        Permission.EMPLOYEE_VIEW.value,
        Permission.CONVERSATION_VIEW.value,
        Permission.MEMORY_VIEW.value,
        Permission.TASK_VIEW.value,
        Permission.DOCUMENT_VIEW.value,
        Permission.SAFETY_VIEW.value,
        Permission.SECURITY_VIEW_POSTURE.value,
        Permission.PRIVACY_VIEW_SETTINGS.value,
        Permission.ANALYTICS_VIEW.value,
        Permission.ANALYTICS_VIEW_EMPLOYEES.value,
        Permission.ANALYTICS_VIEW_WORKFLOWS.value,
        # SaaS Control Plane
        Permission.SAAS_VIEW_PLAN.value,
        Permission.SAAS_VIEW_USAGE.value,
    },
}


def get_role_permissions(role: str) -> Set[str]:
    """Returns the set of permission strings for a given role name."""
    return ROLE_PERMISSIONS.get(role.upper(), set())


def has_permission(role: str, permission: str) -> bool:
    """Checks whether a role possesses a specific permission."""
    return permission in get_role_permissions(role)
