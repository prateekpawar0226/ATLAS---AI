"""Safe, isolated Demo Mode workspace service."""

from typing import Dict, Any, List


class DemoWorkspaceService:
    """Provides isolated, synthetic demo workspace data for product evaluation."""

    DEMO_ORGANIZATION = {
        "id": "demo-org-synthetic-9999",
        "name": "Acme Global Dynamics (Demo)",
        "slug": "acme-global-demo",
        "is_demo": True,
        "plan": "PROFESSIONAL",
    }

    DEMO_EMPLOYEES = [
        {
            "id": "demo-emp-aria-001",
            "name": "Aria (Demo)",
            "role": "HR Specialist",
            "status": "active",
            "responsibilities": "Guidance on workplace benefits, annual leave calculations, and employee onboarding.",
            "system_instructions": "You are Aria, a friendly and compliant HR Specialist. Ground your answers in Acme policies.",
            "tools": ["knowledge_search", "calculator", "current_datetime"],
        },
        {
            "id": "demo-emp-cyrus-002",
            "name": "Cyrus (Demo)",
            "role": "Research Analyst",
            "status": "active",
            "responsibilities": "Market intelligence synthesis, competitor benchmarking, and quarterly trend extraction.",
            "system_instructions": "You are Cyrus, an analytical research specialist. Provide structured executive briefings.",
            "tools": ["knowledge_search", "calculator"],
        },
    ]

    DEMO_DOCUMENTS = [
        {
            "id": "demo-doc-handbook-001",
            "title": "Acme Employee Handbook 2026",
            "file_type": "PDF",
            "status": "PROCESSED",
            "chunk_count": 18,
            "snippet": (
                "Section 4.2 - Annual Leave Policy: Full-time team members accrue 24 days of paid time off per calendar year. "
                "Unused leave up to 5 days rolls over to the following year. Parental leave provides 16 weeks of fully paid leave."
            ),
        },
        {
            "id": "demo-doc-travel-002",
            "title": "Corporate Travel & Expense Policy",
            "file_type": "PDF",
            "status": "PROCESSED",
            "chunk_count": 12,
            "snippet": (
                "Domestic business travel per diem allows up to $75/day for meals without receipts. Hotel caps are set at $250/night."
            ),
        },
    ]

    DEMO_TASKS = [
        {
            "id": "demo-task-onboarding-001",
            "title": "Generate Senior Engineer Onboarding Plan",
            "status": "COMPLETED",
            "steps_count": 4,
            "result_summary": "Created structured 30-60-90 day technical onboarding schedule with mentor pairings.",
        },
        {
            "id": "demo-task-leave-002",
            "title": "Verify Q3 Leave Entitlement Calculations",
            "status": "COMPLETED",
            "steps_count": 3,
            "result_summary": "Calculated team accruals and flagged 2 employees with rollover caps approaching.",
        },
    ]

    DEMO_CONNECTORS = [
        {
            "id": "demo-conn-drive-001",
            "connector_type": "google_drive",
            "display_name": "Acme Google Drive (Mock)",
            "status": "CONNECTED",
            "health_status": "HEALTHY",
            "capabilities": ["google_drive.files.search", "google_drive.files.read"],
        },
        {
            "id": "demo-conn-slack-002",
            "connector_type": "slack",
            "display_name": "Acme Slack Workspace (Mock)",
            "status": "CONNECTED",
            "health_status": "HEALTHY",
            "capabilities": ["slack.messages.post", "slack.channels.list"],
        },
    ]

    DEMO_CONVERSATIONS = [
        {
            "id": "demo-conv-001",
            "employee_id": "demo-emp-aria-001",
            "title": "Annual Leave Inquiries",
            "messages": [
                {
                    "role": "user",
                    "content": "What is our annual leave policy and how many days can I roll over?",
                },
                {
                    "role": "assistant",
                    "content": (
                        "According to **Section 4.2 of the Acme Employee Handbook 2026**, full-time team members accrue **24 days** "
                        "of paid time off annually. You may roll over a maximum of **5 unused days** into the following year."
                    ),
                    "source_attribution": "Acme Employee Handbook 2026 (Section 4.2)",
                    "grounded": True,
                },
            ],
        }
    ]

    @classmethod
    def get_demo_workspace_bundle(cls) -> Dict[str, Any]:
        """Return the complete, self-contained synthetic demo environment."""
        return {
            "organization": cls.DEMO_ORGANIZATION,
            "employees": cls.DEMO_EMPLOYEES,
            "documents": cls.DEMO_DOCUMENTS,
            "tasks": cls.DEMO_TASKS,
            "connectors": cls.DEMO_CONNECTORS,
            "conversations": cls.DEMO_CONVERSATIONS,
            "is_synthetic": True,
            "notice": "Demo Mode uses synthetic data and simulated responses only. Real customer data is strictly isolated.",
        }
