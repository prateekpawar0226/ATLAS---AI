"""Safe, isolated Demo Mode workspace service with full enterprise sample dataset and public API intelligence."""

from typing import Dict, Any, List


class DemoWorkspaceService:
    """Provides isolated, synthetic demo workspace data for full enterprise product evaluation."""

    DEMO_ORGANIZATION = {
        "id": "demo-org-synthetic-9999",
        "name": "Acme Global Dynamics (Demo)",
        "slug": "acme-global-demo",
        "is_demo": True,
        "plan": "ENTERPRISE",
        "industry": "Enterprise Cloud & Software Solutions",
        "headquarters": "San Francisco, CA & London, UK",
        "employee_count": "1,450",
    }

    DEMO_FEATURE_OVERVIEW = [
        {
            "id": "pillar_workforce",
            "name": "Autonomous AI Employees",
            "tagline": "Specialized departmental digital specialists",
            "description": "Deploy role-specific AI employees equipped with persistent memory, tool permissions, and grounded reasoning.",
            "metrics": "8 Pre-Seeded Roles | 99.4% SLA Adherence | Sub-200ms Execution",
            "image_ref": "/images/workforce.jpg",
        },
        {
            "id": "pillar_tasks",
            "name": "Governed Multi-Step Tasks",
            "tagline": "Deterministic execution with human approval checkpoints",
            "description": "Orchestrate complex workflows across departments with step-by-step auditability and human-in-the-loop controls.",
            "metrics": "10 Active Workflows | 100% Audit Coverage | Zero Unsanctioned Actions",
            "image_ref": "/images/architecture.jpg",
        },
        {
            "id": "pillar_knowledge",
            "name": "Enterprise Knowledge RAG",
            "tagline": "Cryptographically isolated corporate retrieval",
            "description": "Multi-tenant vector search with automatic citation attribution and source grounding validation.",
            "metrics": "6 Processed Manuals | 1,536-dim Embeddings | Sub-50ms Vector Search",
            "image_ref": "/images/governance.jpg",
        },
        {
            "id": "pillar_connectors",
            "name": "Public Data Feeds & Enterprise Connectors",
            "tagline": "Real-world data indexing from open-source & SaaS providers",
            "description": "Access zero-auth real-time public APIs (Frankfurter FX, Open-Meteo, Wikipedia, GitHub, Hacker News) and SaaS bridges.",
            "metrics": "5 Public Open-Source APIs | 4 Enterprise Bridges (Slack/Drive/365/Calendar)",
            "image_ref": "/images/analytics.jpg",
        },
        {
            "id": "pillar_analytics",
            "name": "Executive Intelligence & Forecasting",
            "tagline": "Real-time cost, token, and ROI observability",
            "description": "Track token burn rates, departmental efficiency gains, and automated task throughput with precision charts.",
            "metrics": "$14.2k Monthly Savings | 3.4x Verified ROI | Full Cost Transparency",
            "image_ref": "/images/analytics.jpg",
        },
        {
            "id": "pillar_security",
            "name": "SOC 2 Type II & Guardrails Shield",
            "tagline": "Deterministic prompt injection & secret leakage defense",
            "description": "Pre-execution security filters, AES-256 encrypted key vaults, and continuous automated compliance checks.",
            "metrics": "SOC 2 / ISO 27001 Ready | 100% Threat Immunity | Zero Plaintext Secrets",
            "image_ref": "/images/governance.jpg",
        },
    ]

    DEMO_EMPLOYEES = [
        {
            "id": "demo-emp-sophia-001",
            "name": "Sophia Vance",
            "role": "Principal Research & Strategy Analyst",
            "status": "active",
            "responsibilities": "Synthesizes market intelligence, conducts technical literature reviews, and drafts executive summaries.",
            "system_instructions": "You are Sophia Vance, an expert corporate research strategist. Deliver structured, grounded, and concise intelligence reports.",
            "tools": ["knowledge_search", "calculator", "current_datetime", "fetch_public_api_data", "search_external_files"],
        },
        {
            "id": "demo-emp-ethan-002",
            "name": "Ethan Walker",
            "role": "Lead Cloud Architect & DevOps AI",
            "status": "active",
            "responsibilities": "Orchestrates multi-cloud infrastructure, reviews Terraform & Kubernetes manifests, monitors latency SLAs, and optimizes cloud FinOps.",
            "system_instructions": "You are Ethan Walker, Lead Cloud Infrastructure Architect. Provide deterministic infrastructure analysis and zero-downtime execution plans.",
            "tools": ["knowledge_search", "calculator", "current_datetime", "fetch_public_api_data", "search_external_files", "search_external_messages"],
        },
        {
            "id": "demo-emp-aria-003",
            "name": "Aria Chen",
            "role": "Global People Operations & HR Partner",
            "status": "active",
            "responsibilities": "Guidance on workplace benefits, annual leave calculations, parental leave, performance cycles, and employee onboarding.",
            "system_instructions": "You are Aria Chen, an empathetic, compliant People Ops Specialist. Ground all answers strictly in corporate handbooks.",
            "tools": ["knowledge_search", "calculator", "current_datetime", "list_calendar_events"],
        },
        {
            "id": "demo-emp-marcus-004",
            "name": "Marcus Sterling",
            "role": "Chief Information Security & Compliance AI",
            "status": "active",
            "responsibilities": "Automates SOC 2 Type II controls, audits ISO 27001 evidence, conducts vendor security reviews, and monitors zero-trust access logs.",
            "system_instructions": "You are Marcus Sterling, enterprise security officer. Enforce strict NIST/SOC 2 standards with zero tolerance for secret leakage.",
            "tools": ["knowledge_search", "calculator", "current_datetime", "search_external_files"],
        },
        {
            "id": "demo-emp-morgan-005",
            "name": "Morgan Hayes",
            "role": "Senior Financial Analyst & SaaS Controller",
            "status": "active",
            "responsibilities": "Calculates ARR/NRR cohorts, forecasts departmental burn rate, builds quarterly financial models, and reconciles SaaS invoicing.",
            "system_instructions": "You are Morgan Hayes, quantitative financial analyst. Ground all projections in verifiable accounting models using AST computation.",
            "tools": ["knowledge_search", "calculator", "current_datetime", "fetch_public_api_data"],
        },
        {
            "id": "demo-emp-elena-006",
            "name": "Elena Rostova",
            "role": "Corporate Legal Counsel & Risk Analyst",
            "status": "active",
            "responsibilities": "Reviews Master Service Agreements (MSAs), evaluates NDA indemnity clauses, ensures GDPR compliance, and audits vendor contracts.",
            "system_instructions": "You are Elena Rostova, Senior Corporate Legal Counsel. Identify non-standard liability caps and draft redline suggestions with precision.",
            "tools": ["knowledge_search", "current_datetime", "search_external_files"],
        },
        {
            "id": "demo-emp-nova-007",
            "name": "Nova Blake",
            "role": "Customer Success & Technical Support Lead",
            "status": "active",
            "responsibilities": "Triages Tier-3 escalated technical incidents, formulates SLA recovery playbooks, and summarizes customer health metrics.",
            "system_instructions": "You are Nova Blake, Lead Technical Customer Success Engineer. Resolve customer inquiries with technical clarity and empathy.",
            "tools": ["knowledge_search", "current_datetime", "search_external_messages"],
        },
        {
            "id": "demo-emp-olivia-008",
            "name": "Olivia Zhang",
            "role": "Growth Marketing & Product Strategist",
            "status": "active",
            "responsibilities": "Conducts competitive battlecard research, drafts product launch kits, formulates SEO content architectures, and analyzes campaign ROI.",
            "system_instructions": "You are Olivia Zhang, Strategic Product Marketing Director. Produce compelling, data-backed positioning and launch assets.",
            "tools": ["knowledge_search", "calculator", "current_datetime", "fetch_public_api_data"],
        },
    ]

    DEMO_DOCUMENTS = [
        {
            "id": "demo-doc-handbook-001",
            "title": "Apex Global Employee Handbook & Workplace Policies (FY2026)",
            "file_type": "PDF",
            "status": "PROCESSED",
            "chunk_count": 28,
            "snippet": (
                "Section 4.2 - Annual Leave & PTO: Full-time employees accrue 24 days of paid time off per calendar year. "
                "Up to 5 unused days roll over automatically into the following year. Parental leave provides 16 weeks of fully paid leave. "
                "Wellness stipend provides $1,200 annually for remote ergonomic equipment and fitness."
            ),
        },
        {
            "id": "demo-doc-soc2-002",
            "title": "SOC 2 Type II & ISO 27001 Information Security Management Standard",
            "file_type": "PDF",
            "status": "PROCESSED",
            "chunk_count": 42,
            "snippet": (
                "Section CC6.1 - Logical Access: Multi-factor authentication (FIDO2/WebAuthn) is enforced on 100% of corporate identities. "
                "All database backups are encrypted at rest with AES-256 and rotated on an automated 90-day key lifecycle."
            ),
        },
        {
            "id": "demo-doc-cloud-003",
            "title": "Cloud Infrastructure Architecture & Disaster Recovery Plan v4.2",
            "file_type": "MARKDOWN",
            "status": "PROCESSED",
            "chunk_count": 34,
            "snippet": (
                "Multi-Region Architecture: Primary services deployed across AWS us-east-1 and us-west-2 with cross-region replication. "
                "RPO is targeted at <= 60 seconds and RTO is guaranteed at <= 15 minutes with automated DNS health failover."
            ),
        },
        {
            "id": "demo-doc-finops-004",
            "title": "FY26 Corporate Financial Model, Unit Economics & Budget Guidance",
            "file_type": "MARKDOWN",
            "status": "PROCESSED",
            "chunk_count": 22,
            "snippet": (
                "Gross Margins target: 78.5%. Annualized Net Revenue Retention target: 124%. "
                "Cloud infrastructure budget allocated at $180,000/quarter with 3-year Compute Savings Plans."
            ),
        },
        {
            "id": "demo-doc-legal-005",
            "title": "Standard Enterprise Master Services Agreement (MSA) & Terms of Sale",
            "file_type": "PDF",
            "status": "PROCESSED",
            "chunk_count": 36,
            "snippet": (
                "Section 8 - Limitation of Liability: Neither party's aggregate liability shall exceed total fees paid in the prior 12 months, "
                "except for breaches of confidentiality, IP infringement, and gross negligence which carry a super-cap of 3x annual contract value."
            ),
        },
        {
            "id": "demo-doc-support-006",
            "title": "Enterprise Technical Support SLA & Severity Level Runbook",
            "file_type": "PDF",
            "status": "PROCESSED",
            "chunk_count": 19,
            "snippet": (
                "Severity 1 (Critical Outage): Initial response <= 15 minutes, 24/7 dedicated bridge, hourly executive status updates. "
                "Severity 2 (High Impact): Response <= 1 hour during business hours."
            ),
        },
    ]

    DEMO_TASKS = [
        {
            "id": "demo-task-soc2-001",
            "title": "SOC 2 Type II Continuous Compliance Evidence Audit",
            "status": "IN_PROGRESS",
            "steps_count": 5,
            "result_summary": "Extracted AWS IAM audit logs and verified 100% MFA compliance. Awaiting Security Director approval for automated evidence export.",
            "priority": "HIGH",
            "employee_name": "Marcus Sterling",
            "requires_approval": True,
        },
        {
            "id": "demo-task-forex-002",
            "title": "Global European & UK FX Currency Exposure Model",
            "status": "COMPLETED",
            "steps_count": 3,
            "result_summary": "Queried live ECB exchange rates via open Frankfurter API; calculated $42,800 FX variance buffer for European subsidiaries.",
            "priority": "HIGH",
            "employee_name": "Morgan Hayes",
            "requires_approval": False,
        },
        {
            "id": "demo-task-market-003",
            "title": "Q3 Generative AI Enterprise Market Intelligence Briefing",
            "status": "COMPLETED",
            "steps_count": 4,
            "result_summary": "Synthesized 18 analyst reports and Hacker News tech discussions to deliver executive briefing on autonomous workforce adoption.",
            "priority": "MEDIUM",
            "employee_name": "Sophia Vance",
            "requires_approval": False,
        },
        {
            "id": "demo-task-finops-004",
            "title": "Cloud FinOps Anomaly Investigation & Downscaling Plan",
            "status": "COMPLETED",
            "steps_count": 4,
            "result_summary": "Identified $14,200/month idle Kubernetes cluster overhead and drafted automated downscaling policy.",
            "priority": "HIGH",
            "employee_name": "Ethan Walker",
            "requires_approval": False,
        },
        {
            "id": "demo-task-onboarding-005",
            "title": "Automate Senior Staff Engineer 30-60-90 Day Technical Onboarding",
            "status": "COMPLETED",
            "steps_count": 3,
            "result_summary": "Generated personalized onboarding matrix, Slack workspace channels, and hardware provisioning checklist.",
            "priority": "MEDIUM",
            "employee_name": "Aria Chen",
            "requires_approval": False,
        },
        {
            "id": "demo-task-legal-006",
            "title": "Vendor MSA Redline Review & GDPR Data Processing Addendum",
            "status": "IN_PROGRESS",
            "steps_count": 4,
            "result_summary": "Flagged uncapped consequential damages in vendor draft. Generated amended redline clause for General Counsel review.",
            "priority": "HIGH",
            "employee_name": "Elena Rostova",
            "requires_approval": True,
        },
    ]

    DEMO_CONNECTORS = [
        {
            "id": "demo-conn-public-apis-000",
            "connector_type": "public_data_feeds",
            "display_name": "Open-Source Public Data Feeds (public-apis)",
            "status": "CONNECTED",
            "health_status": "HEALTHY",
            "capabilities": ["public_apis.currency", "public_apis.weather", "public_apis.wikipedia", "public_apis.github", "public_apis.tech_news"],
            "synced_items_count": 520,
            "last_synced_at": "2026-08-19T22:00:00Z",
        },
        {
            "id": "demo-conn-drive-001",
            "connector_type": "google_drive",
            "display_name": "Apex Enterprise Google Drive",
            "status": "CONNECTED",
            "health_status": "HEALTHY",
            "capabilities": ["google_drive.files.search", "google_drive.files.read", "google_drive.folders.list"],
            "synced_items_count": 142,
            "last_synced_at": "2026-08-19T21:00:00Z",
        },
        {
            "id": "demo-conn-slack-002",
            "connector_type": "slack",
            "display_name": "Apex Global Slack Workspace",
            "status": "CONNECTED",
            "health_status": "HEALTHY",
            "capabilities": ["slack.messages.post", "slack.channels.list", "slack.messages.search"],
            "synced_items_count": 18,
            "last_synced_at": "2026-08-19T21:15:00Z",
        },
        {
            "id": "demo-conn-m365-003",
            "connector_type": "microsoft_365",
            "display_name": "Microsoft 365 Exchange & SharePoint",
            "status": "CONNECTED",
            "health_status": "HEALTHY",
            "capabilities": ["microsoft_365.mail.read", "microsoft_365.sharepoint.search"],
            "synced_items_count": 89,
            "last_synced_at": "2026-08-19T20:45:00Z",
        },
        {
            "id": "demo-conn-cal-004",
            "connector_type": "google_calendar",
            "display_name": "Corporate Executive Google Calendar",
            "status": "CONNECTED",
            "health_status": "HEALTHY",
            "capabilities": ["calendar.events.list", "calendar.events.create"],
            "synced_items_count": 45,
            "last_synced_at": "2026-08-19T21:20:00Z",
        },
    ]

    DEMO_CONVERSATIONS = [
        {
            "id": "demo-conv-001",
            "employee_id": "demo-emp-sophia-001",
            "title": "Q3 Enterprise Market Intelligence Analysis",
            "messages": [
                {
                    "role": "user",
                    "content": "Sophia, summarize the top strategic priorities for autonomous enterprise AI agent adoption in Q3.",
                },
                {
                    "role": "assistant",
                    "content": (
                        "Based on our strategic research repository and enterprise market telemetry, here are the top 3 executive priorities:\n\n"
                        "1. **Deterministic Safety & Guardrail Architecture**: Enterprises are prioritizing platforms with pre-execution prompt injection defense and zero-data-leakage guarantee.\n"
                        "2. **Governed Tool Invocations with Human Approval Gates**: Shifting from open-ended chat to structured multi-step task execution with human manager approval checkpoints.\n"
                        "3. **Multi-Tenant Boundary Isolation**: Ensuring zero cross-organization leakage with cryptographic key rotation and strict RBAC scopes."
                    ),
                    "source_attribution": "FY26 Strategy Report §3.1",
                    "grounded": True,
                },
            ],
        },
        {
            "id": "demo-conv-002",
            "employee_id": "demo-emp-aria-003",
            "title": "Annual Leave & Benefits Inquiry",
            "messages": [
                {
                    "role": "user",
                    "content": "What is our annual leave policy and how many days can I roll over to next year?",
                },
                {
                    "role": "assistant",
                    "content": (
                        "According to **Section 4.2 of the Apex Global Employee Handbook 2026**, full-time team members accrue **24 days** "
                        "of paid time off annually. You may roll over a maximum of **5 unused days** into the following year automatically. "
                        "Additionally, parental leave provides **16 weeks of fully paid leave**."
                    ),
                    "source_attribution": "Apex Global Employee Handbook 2026 (Section 4.2)",
                    "grounded": True,
                },
            ],
        },
    ]

    @classmethod
    def get_demo_workspace_bundle(cls) -> Dict[str, Any]:
        """Return the complete, self-contained synthetic demo environment."""
        return {
            "organization": cls.DEMO_ORGANIZATION,
            "feature_overview": cls.DEMO_FEATURE_OVERVIEW,
            "employees": cls.DEMO_EMPLOYEES,
            "documents": cls.DEMO_DOCUMENTS,
            "tasks": cls.DEMO_TASKS,
            "connectors": cls.DEMO_CONNECTORS,
            "conversations": cls.DEMO_CONVERSATIONS,
            "is_synthetic": True,
            "notice": "Demo Mode uses synthetic data and simulated responses only. Real customer data and credentials are strictly isolated.",
        }
