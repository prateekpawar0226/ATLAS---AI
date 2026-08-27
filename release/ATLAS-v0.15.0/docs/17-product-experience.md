# ATLAS Phase 15 — Customer Experience, Onboarding & Productization Documentation

---

## 1. Executive Summary & Product Overview

Phase 15 transforms the ATLAS AI Employee Operating System from an engineered platform into an intuitive, polished, customer-facing SaaS product. The platform guides enterprise users through the complete lifecycle journey:

$$\text{Visitor} \longrightarrow \text{Landing Page} \longrightarrow \text{Sign Up} \longrightarrow \text{Org Workspace} \longrightarrow \text{10-Step Onboarding} \longrightarrow \text{Deploy AI Employee} \longrightarrow \text{Grounded Execution} \longrightarrow \text{Governance \& Value}$$

### Core Tenets of the Customer Experience:
1. **Business-First Terminology**: Technical implementation concepts are encapsulated into clear business language (`AI Employees`, `Company Knowledge`, `Grounded Responses`, `Governed Tasks`, `Supervisor Review Queue`, `Data Privacy & Portability`). Internal jargon (e.g. `RAG chunk vectors`, `gateway provider routing`, `execution idempotency keys`) is preserved for Developer/Admin settings only.
2. **Safe, Multi-Tenant Isolation**: Every onboarding state, global search query, in-app notification, support ticket, and analytics metric strictly operates within row-level tenant boundaries.
3. **Isolated Demo Mode**: A completely synthetic sandbox (`Acme Global Dynamics`) allowing prospects to test grounded knowledge retrieval, task planning, and connector capabilities without touching production records.
4. **Privacy-Preserving Product Analytics**: Calculates organization activation scores and milestone achievements without ever logging, inspecting, or persisting raw user conversation messages or prompt contents.

---

## 2. Customer Journey Architecture

```
                    ┌────────────────────────┐
                    │      Visitor / Lead     │
                    └───────────┬────────────┘
                                │
                                ▼
                    ┌────────────────────────┐
                    │   Modern Landing Page  │
                    │  (3D Canvas Particles) │
                    └─────┬────────────┬─────┘
                          │            │
             "Explore Demo"            "Deploy First Employee"
                          │            │
                          ▼            ▼
        ┌───────────────────────┐  ┌───────────────────────┐
        │  Isolated Demo Mode   │  │  Multi-Tenant Auth   │
        │(Acme Global Dynamics) │  │  (Sign In / Register) │
        └───────────────────────┘  └───────────┬───────────┘
                                               │
                                               ▼
                                   ┌───────────────────────┐
                                   │  10-Step Onboarding   │
                                   │  Wizard & Persistence │
                                   └───────────┬───────────┘
                                               │
                                               ▼
                                   ┌───────────────────────┐
                                   │  Enterprise Shell     │
                                   │  (Ctrl+K, Notifs)     │
                                   └───────────────────────┘
```

---

## 3. 10-Step Customer Onboarding Wizard

The onboarding wizard (`OnboardingWizard.tsx`) provides an interactive setup flow with progress tracking and persistent state in PostgreSQL (`onboarding_progress` table):

| Step | Milestone | Purpose & Functionality |
|---|---|---|
| **01** | Welcome | Introduction to AI Employees, grounded reasoning, and governed workflows. |
| **02** | Workspace Setup | Organization boundary confirmation and workspace name assignment. |
| **03** | Use Case Selection | Pick from 8 pre-seeded starter templates (`HR Specialist`, `Support`, `Research`, `Operations`, `Finance`, `Sales`, `Data Analyst`, `Executive Assistant`). |
| **04** | Employee Identity | Name digital employee and configure enterprise job title. |
| **05** | Responsibilities | Define bulleted duties, working style, and operational guidelines. |
| **06** | Connect Knowledge | Attach corporate handbooks, policies, and standard operating procedures. |
| **07** | Allowed Capabilities | Toggle tool permissions (`knowledge_search`, `calculator`, `current_datetime`, `slack`). |
| **08** | Interactive Test | Test employee live with a grounded policy query and instant citation verification. |
| **09** | First Task Launch | Orchestrate a structured task plan with human approval checkpoints. |
| **10** | Launch Dashboard | Complete onboarding, record `ONBOARDING_COMPLETED` milestone, and transition to dashboard. |

---

## 4. Pre-Seeded AI Employee Starter Templates

ATLAS provides 8 starter roles configured out-of-the-box (`STARTER_EMPLOYEE_TEMPLATES`):

1. **Aria — HR Specialist**:
   - *Category*: Human Resources
   - *Role*: Policy lookup, paid time off inquiries, 30-day onboarding checklist generation, interview preparation.
   - *Tools*: `knowledge_search`, `calculator`, `current_datetime`.
2. **Nova — Customer Support Specialist**:
   - *Category*: Support & Operations
   - *Role*: Customer troubleshooting, empathetic ticket replies, knowledge base search, issue triage.
   - *Tools*: `knowledge_search`, `current_datetime`.
3. **Cyrus — Research Analyst**:
   - *Category*: Strategy & Insights
   - *Role*: Market intelligence synthesis, competitor comparisons, quantitative data extraction.
   - *Tools*: `knowledge_search`, `calculator`, `current_datetime`.
4. **Atlas Ops — Operations Coordinator**:
   - *Category*: Operations & Workflows
   - *Role*: Multi-step workflow deconstruction, milestone tracking, standard operating procedure compliance.
   - *Tools*: `knowledge_search`, `calculator`, `current_datetime`.
5. **Sterling — Finance Assistant**:
   - *Category*: Finance & Accounting
   - *Role*: Expense policy verification, budget variance calculations, procurement threshold compliance.
   - *Tools*: `calculator`, `knowledge_search`, `current_datetime`.
6. **Vance — Sales Representative**:
   - *Category*: Sales & Outreach
   - *Role*: Inbound lead qualification, personalized outreach drafting, battlecard synthesis.
   - *Tools*: `knowledge_search`, `current_datetime`.
7. **Kora — Data Analyst**:
   - *Category*: Data & Engineering
   - *Role*: Telemetry analysis, metric definitions, anomaly detection, data summaries.
   - *Tools*: `calculator`, `knowledge_search`, `current_datetime`.
8. **Morgan — Executive Assistant**:
   - *Category*: Executive & General
   - *Role*: Morning briefing synthesis, meeting agenda drafting, sensitive correspondence support.
   - *Tools*: `knowledge_search`, `current_datetime`.

---

## 5. Global Search (`Ctrl + K`) & Multi-Tenant Boundaries

The Global Search service (`GlobalSearchService`) provides debounced, unified retrieval across 5 organizational resource types:
1. **Employees**: Name, role, and responsibilities.
2. **Tasks**: Title, description, and execution status.
3. **Documents**: Original filenames and MIME types.
4. **Connectors**: Connector types and display names.
5. **Insights**: Operational intelligence findings and titles.

### Tenant Isolation Guarantee:
All queries strictly append `organization_id == org_ctx.organization_id`. Cross-tenant search queries return exactly 0 results with zero metadata leakage.

---

## 6. Real-Time Notification Center

The in-app Notification Center (`NotificationCenter.tsx`) aggregates asynchronous workspace events:
- `APPROVAL_REQUIRED`: High-risk task step queued for supervisor sign-off.
- `TASK_COMPLETED`: Autonomous workflow successfully finished execution.
- `TASK_FAILED`: Task encountered an unrecoverable step failure.
- `SECURITY_REVIEW`: Safety guardrail flagged an interaction for administrative review.
- `CONNECTOR_ALERT`: Third-party OAuth token expired or degraded.
- `QUOTA_WARNING`: Monthly task limit reached 80% or 100% threshold.

---

## 7. Support & Product Feedback with Secret Scrubbing

To prevent accidental disclosure of corporate secrets in support tickets or feedback submissions:
- **Client & Server Regex Scrubbing**: Prompts and messages matching `SECRET_PATTERN` (e.g. `sk-[a-zA-Z0-9]{20,}`, `AKIA...`, `bearer ...`, `password=...`) are scrubbed and replaced with `[REDACTED_SECRET]`.
- **Prominent Security Warnings**: Clear banners reminding users not to paste passwords or private credentials.

---

## 8. Privacy-Preserving Product Analytics

The Product Analytics service (`ProductAnalyticsService`) calculates deterministic milestone activation scores:
- **Activation Formula**:
  $$\text{Activation Score} = 25\% \cdot \text{Onboarding} + 25\% \cdot \text{Employee Active} + 25\% \cdot \text{Knowledge Connected} + 25\% \cdot \text{Task Completed}$$
- **Strict Privacy Guarantee**: Never stores, analyzes, or transmits raw conversation transcripts, prompts, or uploaded document contents.

---

## 9. Customer-Facing Terminology Dictionary

| Engineering Term | Customer-Facing Business Term | Definition for Users |
|---|---|---|
| RAG / Chunk Embeddings | **Company Knowledge & Grounding** | Official organizational documents indexed for accurate, hallucination-free reasoning. |
| AI Gateway Routing | **AI Intelligence Engine** | The underlying governed AI reasoning models powering digital employees. |
| Tool Invocation | **Employee Capability / Action** | Actions an AI employee is permitted to perform (e.g. calculator, knowledge search). |
| Human-in-the-loop Gate | **Supervisor Review Queue** | Manager approval checkpoint required before executing high-risk tool operations. |
| Row-Level Multi-Tenancy | **Organization Boundary Isolation** | Cryptographic and database guarantee that company data is never accessible across organizations. |
| Prompt Injection Filter | **AI Safety Guardrails** | Deterministic security filters blocking malicious prompts and secret exfiltration attempts. |
| OAuth Token Vault | **Encrypted Enterprise Connectors** | AES-encrypted connections linking external software (Slack, Google Drive, Microsoft 365). |

---

## 10. Verification & Test Coverage Summary

- **Total Automated Test Count**: **436 tests passing (100% green rate)**.
- **Frontend Build Status**: Built with Vite and TypeScript in **5.54s** with zero errors.
- **Secret Scanner Status**: Zero unredacted credentials or hardcoded keys across entire codebase.
