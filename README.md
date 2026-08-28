# ATLAS — AI Employee Operating System

[![Live Demo](https://img.shields.io/badge/Live%20Production-atlas--ai--vie1.onrender.com-blue?style=for-the-badge&logo=render)](https://atlas-ai-vie1.onrender.com)
![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Status](https://img.shields.io/badge/release-RELEASED-brightgreen.svg)
![Tests](https://img.shields.io/badge/tests-481%20passing-success.svg)
![Security](https://img.shields.io/badge/secrets-0%20leaks-success.svg)

> **Live Cloud Instance**: [https://atlas-ai-vie1.onrender.com](https://atlas-ai-vie1.onrender.com) — *Deployed 24/7 with interactive Admin & Test Studio, AI Employees, and Vectorized Knowledge.*

ATLAS is an enterprise-grade AI Employee Operating System for deploying specialized digital employees that reason over company knowledge, execute governed tools, maintain cross-interaction memory, orchestrate structured multi-step tasks with human approval gates, enforce deterministic AI safety & reliability guardrails, operate within strict multi-tenant organization boundaries with granular RBAC permissions, securely connect to external business systems (Google Drive, Slack, Microsoft 365, Calendar) with encrypted credentials at rest, maintain auditable records, and undergo continuous quality benchmarking, observability, and commercial quota governance.

---

## 🚀 One-Click Windows Quickstart

For Windows users (Windows 10 / 11):

1. **Clone the repository**:
   ```bash
   git clone https://github.com/your-org/atlas.git
   cd atlas
   ```
2. **Double-click `start.bat`** (or execute from terminal):
   ```cmd
   start.bat
   ```
3. **Wait for startup sequence**:
   - `[1/6]` Prerequisite checks (Python 3.10+, Node.js 18+, Docker)
   - `[2/6]` Database schema and synthetic beta seeder initialization
   - `[3/6]` FastAPI Backend (port 8000) & React Vite Frontend (port 5173) launch
   - `[4/6]` Health probe verification on `GET /health/ready`
   - `[5/6]` Release gate verification (Score: 100/100, `RELEASED`)
   - `[6/6]` Default browser opens automatically to **`http://localhost:5173`**
4. **To stop all services**:
   ```cmd
   stop.bat
   ```

---

## 📌 Release Status: Phase 17 — Commercial Production Launch (v1.0.0)

ATLAS Version **1.0.0** (Release Candidate: `1.0.0-rc.1`) is officially released:

- **Pluggable Commercial Billing Architecture**: Decoupled `PaymentProvider` abstraction (`MockPaymentProvider`, `StripePaymentProvider`), `SubscriptionService`, full subscription state machine (`TRIAL`, `ACTIVE`, `PAST_DUE`, `GRACE`, `CANCELLED`, `EXPIRED`, `SUSPENDED`), and signature-verified webhook security (HMAC-SHA256, 300s replay bounds, event idempotency deduplication).
- **One-Click Windows Developer & Demo Suite**: `start.bat`, `stop.bat`, and `reset-dev.bat` orchestrating service lifecycle with structured logging to `logs/startup/`.
- **Customer-Facing Legal Placeholders**: Privacy Policy, Terms of Service, Acceptable Use Policy, and Security Overview publishing hooks with clear legal review notices.
- **Final Release Gate Engine v1.0**: 20 operational release check areas evaluating reliability, security, multi-tenancy, database health, backup/restore, circuit breakers, connectors, guardrails, workflows, latency budgets, frontend build, accessibility, configuration, observability, billing, startup scripts, and documentation (`GET /api/v1/release/readiness`).
- **Production Deployment Package**: `.env.production.example`, `docker-compose.prod.yml`, hardened `deployment/nginx.conf`, and 10-step deployment sequence runbook (`deployment/DEPLOYMENT.md`).
- **Automated Release Packager**: `scripts/build_release_package.py` generating clean release zip bundle (`release/ATLAS-v1.0.0.zip`) with SHA-256 digest and strict exclusion of development secrets and cache files.
- **Comprehensive Automated Test Suite**: **481 Pytest tests** passing at 100% green rate with 0 security findings.

---

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend Core** | Python 3.13, FastAPI, Pydantic v2, SQLAlchemy 2.0, Uvicorn, Alembic |
| **Commercial Billing** | BillingService, MockPaymentProvider, StripePaymentProvider, HMAC-SHA256 Webhook Security |
| **Observability & Readiness** | Correlation Context (`X-Request-ID`), SensitiveDataFilter, In-Memory Metrics ($P_{50}/P_{95}/P_{99}$), ReleaseGateEngine v1.0, CostTelemetry |
| **Product Experience** | LandingPage, OnboardingWizard, 8 AI Starter Roles, Global Search (Ctrl+K), NotificationCenter, SupportModal, DemoModeBanner, LegalModals |
| **Security & Privacy** | Threat Model, Security Control Registry, KeyProvider, KeyRotationService, CSV Formula Sanitizer, Portability Exporter, Retention Engine |
| **DevOps & Operations** | Multi-stage Docker, Non-Root `appuser`, Nginx Reverse Proxy, Liveness & Readiness Probes, SHA-256 Backups, Secret Scanner, Load Benchmark |
| **SaaS Control Plane** | Plan Catalog & Versioning, Entitlement Resolver, Period Quota Engine, Atomic Quota Reservations, Idempotent Usage Tracker |
| **Enterprise Connectors** | BaseConnector, ConnectorRegistry, Fernet AES Credential Encryption, MockProvider, OAuthStateManager |
| **AI Gateway & Guardrails** | CircuitBreaker, Bounded Retries with Jitter, PromptInjectionDetector, SecretLeakageDetector, GroundingValidator, AST Calculator |
| **Database** | PostgreSQL 16 / SQLite Fixtures (Alembic Migrations `0001` through `0013`) |
| **Frontend** | React 18, TypeScript, Vite, CSS Tokens, Lucide Icons, ApplicationShell, BetaReadinessCenter, SaaSControlCenter |
| **Testing & Verification** | Pytest, FastAPI TestClient, Multi-threaded Load Simulator (481 tests, 100% pass) |

---

## 🔧 Manual Startup Guide

### 1. Backend Setup
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows: venv\Scripts\activate | Linux/macOS: source venv/bin/activate
pip install -r requirements.txt

# Run migrations & schema creation
python -c "import sys, os; sys.path.insert(0, os.path.abspath('backend')); from app.db.session import engine, Base; Base.metadata.create_all(bind=engine)"

# Start FastAPI server
uvicorn app.main:create_application --factory --port 8000 --reload
```

### 2. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
Open **`http://localhost:5173`** in your browser.

---

## ⚙️ Production Deployment

See [deployment/DEPLOYMENT.md](file:///c:/Users/SAKSHI/Desktop/ATLAS_v0_1_Documentation/deployment/DEPLOYMENT.md) for the 10-step production deployment sequence.

```bash
cp .env.production.example .env.production
# Populate production secrets in .env.production
docker compose -f docker-compose.prod.yml up -d --build
```

---

## 🔍 Troubleshooting Matrix

| Issue | Root Cause | Resolution |
|---|---|---|
| **Port 8000 already in use** | Stray Python process | Run `stop.bat` or `netstat -aon \| findstr :8000` and kill the PID. |
| **Port 5173 already in use** | Stray Vite dev server | Run `stop.bat` or specify a custom port in `vite.config.ts`. |
| **Docker not detected** | Docker Desktop is not running | `start.bat` will automatically fall back to native local Python/Node execution mode. |
| **Database disconnected** | PostgreSQL server inactive | Ensure PostgreSQL is running on port 5432 or use default SQLite dev mode. |
| **AI Provider rate limited** | Upstream provider quota reached | AI Gateway circuit breaker will trip to `OPEN` and automatically attempt recovery after 30s. |

---

## 📜 Legal & Compliance Notice

Technical safeguards, encryption standards, and legal placeholder publishing hooks (Privacy Policy, Terms of Service, Acceptable Use Policy, Security Overview) are included in this release. Official compliance certifications (e.g. SOC 2 Type II, ISO 27001) require external third-party organizational audits.
