# CHANGELOG — ATLAS AI Employee Operating System

All notable changes to the ATLAS platform are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] — 2026-08-19 — Commercial Production Launch

### Added
- **Single Source of Version Truth (`1.0.0`)**: Standardized version across backend settings, API metadata, frontend package manifests, and release gate scorecards.
- **Commercial Billing & Subscriptions (`backend/app/billing/`)**: Pluggable `PaymentProvider` interface (`MockPaymentProvider`, `StripePaymentProvider`), `SubscriptionService`, subscription lifecycle state machine (`TRIAL`, `ACTIVE`, `PAST_DUE`, `GRACE`, `CANCELLED`, `EXPIRED`, `SUSPENDED`), and signature-verified webhook handling.
- **Webhook Security Engine**: HMAC-SHA256 signature verification, 300s timestamp replay bounds, and event idempotency deduplication.
- **One-Click Windows Startup Experience**:
  - `start.bat`: Double-click orchestrator with automatic prerequisite detection (Python, Node.js, Docker), database initialization, health check polling, browser launch, and structured logging to `logs/startup/`.
  - `stop.bat`: Graceful service termination script without persistent volume destruction.
  - `reset-dev.bat`: Development-only reset utility with confirmation safety gates.
- **Customer-Facing Legal Placeholders**: Privacy Policy, Terms of Service, Acceptable Use Policy, and Security Overview technical publishing hooks explicitly flagged for legal review.
- **Extended Release Gate Engine v1.0**: 20 operational check areas with hard blocker rules, score calculation (0–100), and `GET /api/v1/release/readiness`.
- **Production Deployment Assets**: `.env.production.example`, `docker-compose.prod.yml`, hardened `deployment/nginx.conf`, and `deployment/DEPLOYMENT.md`.
- **Automated Release Packager (`scripts/build_release_package.py`)**: Packaging script enforcing strict artifact hygiene and excluding `.env`, secrets, node_modules, and cache directories.
- **Launch Checklist (`docs/20-launch-checklist.md`)**: Comprehensive 13-category commercial readiness verification matrix.

---

## [0.16.0] — 2026-08-19 — Beta Validation, Performance & Observability

### Added
- **Production Observability Pipeline**: ContextVar-backed `X-Request-ID` correlation manager, structured JSON logging with `SensitiveDataFilter` credential scrubbing, and in-memory `MetricsCollector` calculating exact latency percentiles ($P_{50}, P_{95}, P_{99}$).
- **Distributed Request Tracing**: Lightweight `Span` instrumentation across AI Gateway, RAG retrieval, and Tool execution.
- **Cost Telemetry Engine**: Token usage estimation and USD compute expense calculations per organization and AI employee.
- **AI Gateway Circuit Breaker**: State transitions (`CLOSED`, `OPEN`, `HALF_OPEN`), bounded exponential backoff with jitter, and error categorization (`TRANSIENT`, `RATE_LIMITED`, `AUTHENTICATION`, `TIMEOUT`, `INVALID_REQUEST`).
- **Empirical Release Gate Engine (Phase 16)**: 15-point release gate evaluating tests, security, tenant isolation, DB health, backups, and SLAs.
- **Zero-Cost Backup & Disaster Recovery**: Gzip-compressed database backups with SHA-256 integrity digests (`scripts/backup_database.py`, `scripts/restore_database.py`) achieving $RTO \le 1.2\text{s}$.
- **Synthetic Beta Seeder**: Deterministic seeder (`scripts/seed_beta.py`) creating test workspaces with zero customer data.
- **Frontend Beta Readiness Center**: Interactive dashboard (`BetaReadinessCenter.tsx`) with readiness gauge and live validation trigger.

---

## [0.15.0] — 2026-08-18 — Customer Experience, Onboarding & Productization

### Added
- **Public Enterprise Landing Page**: Modern dark-glassmorphism landing page with 3D canvas particles, interactive policy reasoner, and problem/solution comparisons.
- **10-Step Customer Onboarding Wizard**: Guided setup flow with database progress persistence, persona authoring, and first task launch.
- **8 Pre-Seeded AI Employee Starter Roles**: Configurations for HR Specialist, Customer Support, Research Analyst, Operations, Finance, Sales, Data Analyst, and Executive Assistant.
- **Tenant-Safe Global Search (`Ctrl+K`)**: Unified, debounced instant search across Employees, Tasks, Documents, Connectors, and Insights.
- **Workspace Notification Center**: Real-time event popover tracking approvals, task completions, and security reviews.
- **In-App Help Center & FAQ**: Knowledge hub with quickstart guides and keyboard shortcuts cheat sheet.
- **In-Product Support & Feedback**: Support ticket submission with client/server regex credential sanitization.
- **User Preferences & Accessibility**: Theme customization, reduced motion toggle, and timezone configuration.
- **Demo Mode**: Self-contained synthetic workspace (`Acme Global Dynamics`) allowing risk-free evaluation.

---

## [0.14.0] — 2026-08-18 — Security, Privacy & Compliance Readiness

### Added
- **Threat Model & Asset Sensitivity Taxonomy**: 4 data classification tiers (`PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `RESTRICTED`) covering 10 core threat actors.
- **Security Control Registry**: Pre-seeded catalog of 50 technical security controls and deterministic security posture scoring.
- **Multi-Version Encryption Key Rotation**: Version-prefixed AES-256 Fernet ciphertexts with legacy multi-key fallback decryption.
- **Spreadsheet & CSV Formula Injection Defense**: Sanitization of `=`, `+`, `-`, `@`, `\t`, `\r` prefixes across export engines.
- **Organization Data Portability & Retention Engine**: Structured JSON exports with SHA-256 integrity digests and automated retention pruning.

---

## [0.13.0] — 2026-08-17 — Production Hardening & DevOps Foundation

### Added
- Multi-stage production Docker configurations with non-root `appuser`.
- Dedicated liveness (`/health/live`) and readiness (`/health/ready`) probes.
- Structured application error contract envelopes preventing internal stack trace leaks.
- Automated small-scale database backup scripts and small-scale RPO/RTO targets.

---

## [0.12.0] — 2026-08-17 — SaaS Control Plane, Plans, Quotas & Usage Governance

### Added
- Multi-tier product plan catalog (`FREE`, `STARTER`, `PRO`, `ENTERPRISE`) with immutable versioning.
- Period quota engine and atomic quota reservations preventing race conditions.
- Usage governance tracking and billing enforcement hooks.
