# ATLAS — AI Employee Operating System

ATLAS is a modular, enterprise-oriented AI Employee Operating System for deploying specialized digital employees that reason over company knowledge, execute governed tools, maintain cross-interaction memory, orchestrate structured multi-step tasks with human approval gates, enforce deterministic AI safety & reliability guardrails, operate within strict multi-tenant organization boundaries with granular RBAC permissions, securely connect to external business systems (Google Drive, Slack, Microsoft 365, Calendar) with encrypted credentials at rest, maintain auditable records, and undergo continuous quality benchmarking and observability.

---

## 📌 Current Status: Phase 16 — Beta Validation, Performance, Observability, Reliability & Production Readiness

This repository is currently in **Phase 16 (Version 0.16.0)**.

Phase 16 establishes **Beta Validation, Performance, Observability, Reliability & Production Readiness**:

- **Production Readiness Scorecard & Release Gates**: Empirical 15-point release gate engine (`ReleaseGateEngine`) computing real-time readiness score (100/100, `BETA READY`) with hard blockers for critical checks (`GET /api/v1/release/readiness`).
- **Structured JSON Logging & Correlation IDs**: Request correlation tracking with `X-Request-ID` and regex secret sanitization (`SensitiveDataFilter`) masking Bearer tokens, API keys, and connection strings.
- **In-Memory Observability Metrics**: High-performance thread-safe `Counter`, `Gauge`, and `Histogram` tracking HTTP, DB, AI, and quota metrics with percentile distributions ($P_{50}, P_{95}, P_{99}$).
- **AI Gateway Circuit Breaker & Reliability**: State transitions (`CLOSED`, `OPEN`, `HALF_OPEN`), bounded exponential backoff with jitter ($\le 2$ retries), and error classification (`TRANSIENT`, `RATE_LIMITED`, `AUTHENTICATION`, `TIMEOUT`, `INVALID_REQUEST`).
- **Cost & Resource Telemetry**: Token usage estimation and USD spend monitoring across organizations, employees, and workflows.
- **Empirical Performance Benchmarks**: Multi-threaded load tests achieving **170.3 journeys/sec** and sub-millisecond database queries ($P_{50}: 0.42\text{ms} - 0.54\text{ms}$).
- **Zero-Cost Backup & Disaster Recovery**: Gzip-compressed database backups with SHA-256 integrity digests, automatic retention pruning, and verified recovery ($RTO \le 1.2\text{s}$).
- **Synthetic Beta Environment**: Zero-risk deterministic seeder (`scripts/seed_beta.py`) for realistic beta testing without real customer data.
- **Beta Readiness Center UI**: Modern interactive dashboard (`BetaReadinessCenter.tsx`) with live validation triggering, check filters, and cost telemetry cards.
- **Comprehensive Automated Test Suite**: **461 Pytest tests** passing at 100% green rate with zero secret leaks.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2.0, Uvicorn, Alembic |
| **Observability & Readiness** | Correlation Context, SensitiveDataFilter, In-Memory Metrics ($P_{50}/P_{95}/P_{99}$), ReleaseGateEngine, CostTelemetry, SystemHealthInspector |
| **Product Experience** | LandingPage, OnboardingWizard, 8 AI Templates, Global Search (Ctrl+K), NotificationCenter, SupportModal, BetaReadinessCenter |
| **Security & Privacy** | Threat Model, Security Control Registry, KeyProvider, KeyRotationService, CSV Formula Sanitizer, Portability Exporter, Retention Engine |
| **DevOps & Operations** | Multi-stage Docker, Non-Root `appuser`, Nginx, Liveness & Readiness Probes, SHA-256 Backups, Secret Scanner, Load Benchmark |
| **SaaS Control Plane** | Plan Catalog & Versioning, Entitlement Resolver, Period Quota Engine, Atomic Quota Reservations, Idempotent Usage Tracker |
| **Enterprise Connectors** | BaseConnector, ConnectorRegistry, Fernet AES Credential Encryption, MockProvider, OAuthStateManager |
| **AI Gateway & Guardrails** | CircuitBreaker, Bounded Retries, PromptInjectionDetector, SecretLeakageDetector, GroundingValidator, AST Calculator, Knowledge Search |
| **Database** | PostgreSQL 16 / SQLite Fixtures (Alembic Migrations `0001` through `0013`) |
| **Frontend** | React 18, TypeScript, Vite, CSS Tokens, Lucide Icons, BetaReadinessCenter, ApplicationShell, LandingPage, OnboardingWizard |
| **Testing & Verification** | Pytest, FastAPI TestClient, Multi-threaded Load Simulator (461 tests, 100% pass) |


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
