"""Default plan tiers, versioning definitions, and seeding logic for ATLAS SaaS Control Plane."""

import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from app.models.saas import Plan, PlanVersion


DEFAULT_PLANS: Dict[str, Dict[str, Any]] = {
    "FREE": {
        "name": "Community Free",
        "description": "Free exploration tier for individual testing and evaluation.",
        "status": "ACTIVE",
        "version": 1,
        "entitlements": {
            "AI_EMPLOYEES": 2,
            "USERS": 3,
            "DOCUMENT_STORAGE": 10 * 1024 * 1024,  # 10 MB
            "DOCUMENT_COUNT": 10,
            "TASK_EXECUTIONS": 50,
            "WORKFLOW_EXECUTIONS": 50,
            "CONNECTORS": False,
            "MEMORY_STORAGE": 100,
            "KNOWLEDGE_SEARCH": True,
            "ADVANCED_ANALYTICS": False,
            "SECURITY_ANALYTICS": False,
            "DATA_EXPORT": False,
            "API_ACCESS": False,
            "CUSTOM_AI_EMPLOYEE": True,
            "HUMAN_APPROVAL": False,
            "PRIORITY_EXECUTION": False,
        },
        "quotas": {
            "MAX_AI_EMPLOYEES": {"limit": 2, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_USERS": {"limit": 3, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_DOCUMENTS": {"limit": 10, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_STORAGE_BYTES": {"limit": 10485760, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_TASK_EXECUTIONS": {"limit": 50, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_WORKFLOW_EXECUTIONS": {"limit": 50, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_AI_INTERACTIONS": {"limit": 200, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_TOOL_EXECUTIONS": {"limit": 100, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_CONNECTOR_OPERATIONS": {"limit": 0, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_MEMORY_RECORDS": {"limit": 100, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_EXPORTS": {"limit": 0, "period": "MONTHLY", "enforcement": "BLOCK"},
        },
    },
    "STARTER": {
        "name": "Team Starter",
        "description": "Standard entry-level package for small organizations with automated AI workflows.",
        "status": "ACTIVE",
        "version": 1,
        "entitlements": {
            "AI_EMPLOYEES": 5,
            "USERS": 10,
            "DOCUMENT_STORAGE": 100 * 1024 * 1024,  # 100 MB
            "DOCUMENT_COUNT": 100,
            "TASK_EXECUTIONS": 500,
            "WORKFLOW_EXECUTIONS": 500,
            "CONNECTORS": True,
            "MEMORY_STORAGE": 1000,
            "KNOWLEDGE_SEARCH": True,
            "ADVANCED_ANALYTICS": True,
            "SECURITY_ANALYTICS": False,
            "DATA_EXPORT": True,
            "API_ACCESS": True,
            "CUSTOM_AI_EMPLOYEE": True,
            "HUMAN_APPROVAL": True,
            "PRIORITY_EXECUTION": False,
        },
        "quotas": {
            "MAX_AI_EMPLOYEES": {"limit": 5, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_USERS": {"limit": 10, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_DOCUMENTS": {"limit": 100, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_STORAGE_BYTES": {"limit": 104857600, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_TASK_EXECUTIONS": {"limit": 500, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_WORKFLOW_EXECUTIONS": {"limit": 500, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_AI_INTERACTIONS": {"limit": 2000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_TOOL_EXECUTIONS": {"limit": 1000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_CONNECTOR_OPERATIONS": {"limit": 500, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_MEMORY_RECORDS": {"limit": 1000, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_EXPORTS": {"limit": 50, "period": "MONTHLY", "enforcement": "BLOCK"},
        },
    },
    "PROFESSIONAL": {
        "name": "Professional",
        "description": "High-volume operational tier with expanded task execution and team collaboration.",
        "status": "ACTIVE",
        "version": 1,
        "entitlements": {
            "AI_EMPLOYEES": 20,
            "USERS": 50,
            "DOCUMENT_STORAGE": 1024 * 1024 * 1024,  # 1 GB
            "DOCUMENT_COUNT": 1000,
            "TASK_EXECUTIONS": 5000,
            "WORKFLOW_EXECUTIONS": 5000,
            "CONNECTORS": True,
            "MEMORY_STORAGE": 10000,
            "KNOWLEDGE_SEARCH": True,
            "ADVANCED_ANALYTICS": True,
            "SECURITY_ANALYTICS": True,
            "DATA_EXPORT": True,
            "API_ACCESS": True,
            "CUSTOM_AI_EMPLOYEE": True,
            "HUMAN_APPROVAL": True,
            "PRIORITY_EXECUTION": True,
        },
        "quotas": {
            "MAX_AI_EMPLOYEES": {"limit": 20, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_USERS": {"limit": 50, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_DOCUMENTS": {"limit": 1000, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_STORAGE_BYTES": {"limit": 1073741824, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_TASK_EXECUTIONS": {"limit": 5000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_WORKFLOW_EXECUTIONS": {"limit": 5000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_AI_INTERACTIONS": {"limit": 15000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_TOOL_EXECUTIONS": {"limit": 10000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_CONNECTOR_OPERATIONS": {"limit": 5000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_MEMORY_RECORDS": {"limit": 10000, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_EXPORTS": {"limit": 500, "period": "MONTHLY", "enforcement": "BLOCK"},
        },
    },
    "BUSINESS": {
        "name": "Business Scale",
        "description": "Enterprise-grade orchestration for multi-department autonomous business units.",
        "status": "ACTIVE",
        "version": 1,
        "entitlements": {
            "AI_EMPLOYEES": 50,
            "USERS": 200,
            "DOCUMENT_STORAGE": 5 * 1024 * 1024 * 1024,  # 5 GB
            "DOCUMENT_COUNT": 5000,
            "TASK_EXECUTIONS": 25000,
            "WORKFLOW_EXECUTIONS": 25000,
            "CONNECTORS": True,
            "MEMORY_STORAGE": 50000,
            "KNOWLEDGE_SEARCH": True,
            "ADVANCED_ANALYTICS": True,
            "SECURITY_ANALYTICS": True,
            "DATA_EXPORT": True,
            "API_ACCESS": True,
            "CUSTOM_AI_EMPLOYEE": True,
            "HUMAN_APPROVAL": True,
            "PRIORITY_EXECUTION": True,
        },
        "quotas": {
            "MAX_AI_EMPLOYEES": {"limit": 50, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_USERS": {"limit": 200, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_DOCUMENTS": {"limit": 5000, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_STORAGE_BYTES": {"limit": 5368709120, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_TASK_EXECUTIONS": {"limit": 25000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_WORKFLOW_EXECUTIONS": {"limit": 25000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_AI_INTERACTIONS": {"limit": 75000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_TOOL_EXECUTIONS": {"limit": 50000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_CONNECTOR_OPERATIONS": {"limit": 25000, "period": "MONTHLY", "enforcement": "BLOCK"},
            "MAX_MEMORY_RECORDS": {"limit": 50000, "period": "LIFETIME", "enforcement": "BLOCK"},
            "MAX_EXPORTS": {"limit": 2500, "period": "MONTHLY", "enforcement": "BLOCK"},
        },
    },
    "ENTERPRISE": {
        "name": "Enterprise Unlimited",
        "description": "Unlimited capacity, dedicated overrides, and tailored governance policies.",
        "status": "ACTIVE",
        "version": 1,
        "entitlements": {
            "AI_EMPLOYEES": "UNLIMITED",
            "USERS": "UNLIMITED",
            "DOCUMENT_STORAGE": "UNLIMITED",
            "DOCUMENT_COUNT": "UNLIMITED",
            "TASK_EXECUTIONS": "UNLIMITED",
            "WORKFLOW_EXECUTIONS": "UNLIMITED",
            "CONNECTORS": True,
            "MEMORY_STORAGE": "UNLIMITED",
            "KNOWLEDGE_SEARCH": True,
            "ADVANCED_ANALYTICS": True,
            "SECURITY_ANALYTICS": True,
            "DATA_EXPORT": True,
            "API_ACCESS": True,
            "CUSTOM_AI_EMPLOYEE": True,
            "HUMAN_APPROVAL": True,
            "PRIORITY_EXECUTION": True,
        },
        "quotas": {
            "MAX_AI_EMPLOYEES": {"limit": -1, "period": "LIFETIME", "enforcement": "ALLOW"},
            "MAX_USERS": {"limit": -1, "period": "LIFETIME", "enforcement": "ALLOW"},
            "MAX_DOCUMENTS": {"limit": -1, "period": "LIFETIME", "enforcement": "ALLOW"},
            "MAX_STORAGE_BYTES": {"limit": -1, "period": "LIFETIME", "enforcement": "ALLOW"},
            "MAX_TASK_EXECUTIONS": {"limit": -1, "period": "MONTHLY", "enforcement": "ALLOW"},
            "MAX_WORKFLOW_EXECUTIONS": {"limit": -1, "period": "MONTHLY", "enforcement": "ALLOW"},
            "MAX_AI_INTERACTIONS": {"limit": -1, "period": "MONTHLY", "enforcement": "ALLOW"},
            "MAX_TOOL_EXECUTIONS": {"limit": -1, "period": "MONTHLY", "enforcement": "ALLOW"},
            "MAX_CONNECTOR_OPERATIONS": {"limit": -1, "period": "MONTHLY", "enforcement": "ALLOW"},
            "MAX_MEMORY_RECORDS": {"limit": -1, "period": "LIFETIME", "enforcement": "ALLOW"},
            "MAX_EXPORTS": {"limit": -1, "period": "MONTHLY", "enforcement": "ALLOW"},
        },
    },
}


def get_default_plan_definition(code: str) -> Optional[Dict[str, Any]]:
    """Returns the default static definition for a plan code."""
    return DEFAULT_PLANS.get(code.upper())


def seed_default_plans(db: Session) -> List[Plan]:
    """Ensures all standard default plans and their initial versions exist in the database."""
    created_or_found: List[Plan] = []

    for code, data in DEFAULT_PLANS.items():
        plan = db.query(Plan).filter(Plan.code == code).first()
        if not plan:
            plan = Plan(
                id=str(uuid.uuid4()),
                code=code,
                name=data["name"],
                description=data["description"],
                status=data["status"],
                version=data["version"],
            )
            db.add(plan)
            db.flush()

            plan_v = PlanVersion(
                id=str(uuid.uuid4()),
                plan_id=plan.id,
                version=1,
                entitlements=data["entitlements"],
                quotas=data["quotas"],
                is_active=True,
            )
            db.add(plan_v)
        else:
            # Ensure version 1 exists
            v1 = db.query(PlanVersion).filter(
                PlanVersion.plan_id == plan.id,
                PlanVersion.version == 1,
            ).first()
            if not v1:
                plan_v = PlanVersion(
                    id=str(uuid.uuid4()),
                    plan_id=plan.id,
                    version=1,
                    entitlements=data["entitlements"],
                    quotas=data["quotas"],
                    is_active=True,
                )
                db.add(plan_v)
        created_or_found.append(plan)

    db.commit()
    return created_or_found
