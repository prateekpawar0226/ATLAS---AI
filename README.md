# ATLAS — AI Employee Operating System

ATLAS is a modular, enterprise-oriented AI Employee Operating System for deploying specialized digital employees that reason over company knowledge, execute governed tools, maintain cross-interaction memory, orchestrate structured multi-step tasks with human approval gates, enforce deterministic AI safety & reliability guardrails, operate within strict multi-tenant organization boundaries with granular RBAC permissions, securely connect to external business systems (Google Drive, Slack, Microsoft 365, Calendar) with encrypted credentials at rest, maintain auditable records, and undergo continuous quality benchmarking and observability.

---

## 📌 Current Status: Phase 15 — Customer Experience, Onboarding & Productization

This repository is currently in **Phase 15 (Version 0.15.0)**.

Phase 15 establishes **Customer Experience, Onboarding & Productization**:

- **Public Enterprise Landing Page**: Modern dark-glassmorphism landing page (`LandingPage.tsx`) with 3D canvas particles, interactive policy reasoner live demo, value comparison, and customer-first copy.
- **10-Step Customer Onboarding Wizard**: Guided setup flow (`OnboardingWizard.tsx`) with database progress persistence, use-case selection, persona authoring, and first task launch.
- **8 Pre-Seeded AI Employee Starter Templates**: Out-of-the-box configurations for HR Specialist, Customer Support, Research Analyst, Operations, Finance, Sales, Data Analyst, and Executive Assistant.
- **Tenant-Safe Global Search (`Ctrl+K`)**: Unified, debounced instant search across Employees, Tasks, Documents, Connectors, and Insights with 100% row-level tenant boundary isolation.
- **Real-Time Notification Center**: Workspace event popover (`NotificationCenter.tsx`) tracking approvals, task completions, and security reviews.
- **Help Center & FAQ System**: Interactive knowledge hub (`HelpCenter.tsx`) with quickstart guides, FAQ accordion, and keyboard shortcuts cheat sheet.
- **In-Product Support & Feedback with Secret Scrubbing**: Support ticket and product feedback dialog (`SupportModal.tsx`) with automatic regex credential sanitization.
- **User Preferences & Accessibility**: Theme customization, reduced motion toggle, timezone selector, and notification toggles (`UserSettingsModal.tsx`).
- **Spotlight Product Tour**: Interactive guided tour (`ProductTour.tsx`) highlighting key workspace modules.
- **Isolated Demo Mode**: Self-contained synthetic workspace (`Acme Global Dynamics`) allowing full exploration without modifying real tenant records.
- **Privacy-Conscious Product Analytics**: Milestone activation scoring without raw prompt or conversation inspection.
- **Comprehensive Automated Test Suite**: **436 Pytest tests** covering Phases 1 through 15 with a 100% pass rate.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2.0, Uvicorn, Alembic |
| **Product Experience** | Onboarding Wizard, 8 AI Templates, Global Search (Ctrl+K), Notification Center, Support & Feedback, Help Center, Demo Mode |
| **Security & Privacy** | Threat Model, Security Control Registry, KeyProvider, KeyRotationService, CSV Formula Sanitizer, Portability Exporter, Retention Engine |
| **DevOps & Operations** | Multi-stage Docker, Non-Root `appuser`, Nginx Reverse Proxy, Liveness & Readiness Probes, SHA-256 Backups, Secret Scanner, Load Benchmark |
| **SaaS Control Plane** | Plan Catalog & Versioning, Entitlement Resolver, Period Quota Engine, Atomic Quota Reservations, Idempotent Usage Tracker |
| **Organizational Analytics** | PostgreSQL Daily Snapshots, Effectiveness Scoring, Bottleneck Detection, Trend Engine, Sanitized CSV/JSON Exports |
| **Enterprise Connectors** | BaseConnector, ConnectorRegistry, Fernet AES Credential Encryption, MockProvider, OAuthStateManager |
| **Auth & Multi-Tenancy** | PBKDF2-HMAC-SHA256, HMAC-SHA256 JWTs, RBAC (`OWNER`/`ADMIN`/`MEMBER`/`VIEWER`), Sliding-Window Rate Limiter |
| **Guardrails & Safety** | GuardrailEngine, PromptInjectionDetector, SecretLeakageDetector, GroundingValidator, ToolSafetyGuard, MemoryAccessGuard, WorkflowSafetyGuard |
| **Workflow Engine** | StateMachine, DeterministicPlanner, PlanValidator, WorkflowExecutor, TaskContext |
| **Memory & Context** | RuleBasedMemoryExtractor, Normalized Deduplication, Recency Ranking, Audit Trails |
| **Evaluation & Quality** | Deterministic Retrieval/Answer/Tool/Memory/Workflow/Guardrail/Connector/Analytics/SaaS/Security Metrics |
| **Observability** | Structured Request Tracer with Correlation IDs, Stage Latencies ($P_{50}, P_{95}$), DevOps Telemetry |
| **AI Gateway & Tools** | OpenAI-compatible Tool Calling & Embeddings, AST Calculator, DateTime, Knowledge Search, Connector Tools |
| **Database** | PostgreSQL 16 (Alembic Migrations `0001` through `0013`) |
| **Frontend** | React 18, TypeScript, Vite, CSS Tokens, Lucide Icons, LandingPage, ApplicationShell, OnboardingWizard, GlobalSearchModal, NotificationCenter, HelpCenter, SupportModal, UserSettingsModal, DemoModeBanner, PrivacyCenter, SafetyCenter, SaaSControlCenter, AnalyticsCenter, ConnectorCenter, SystemStatus |
| **Testing** | Pytest, FastAPI TestClient, In-memory SQLite fixtures, Mock Gateway & Judges (436 tests) |


---

## 🚀 Quickstart Guide

### 1. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start FastAPI server
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### 3. Run Automated Tests
```bash
cd backend
python -m pytest ../tests/ -v
```
