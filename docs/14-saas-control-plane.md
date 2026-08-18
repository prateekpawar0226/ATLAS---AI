# ATLAS Phase 12 — SaaS Control Plane, Plans, Quotas & Usage Governance

## Overview

The ATLAS SaaS Control Plane establishes the commercial and governance foundation of the ATLAS AI Employee Operating System. It defines and enforces product tiers, capability entitlements, period-bucketed resource quotas, and idempotent usage accounting across multi-tenant organizations without coupling to specific payment gateway implementations.

---

## Core Domain Separation

The SaaS Control Plane strictly distinguishes five foundational concepts:

1. **PLAN**: A commercial product template (e.g. `FREE`, `STARTER`, `PROFESSIONAL`, `BUSINESS`, `ENTERPRISE`) defining standard allocations and pricing tiers.
2. **ENTITLEMENT**: A capability flag or threshold indicating whether an organization is authorized to access a feature (`BOOLEAN`, `INTEGER_LIMIT`, `NUMERIC_LIMIT`, `UNLIMITED`).
3. **QUOTA**: The quantitative boundary allocated for a specific metric over a defined time period (`LIFETIME`, `DAILY`, `WEEKLY`, `MONTHLY`).
4. **USAGE**: The cumulative accounting of consumed resources recorded idempotently through events and bucket partitions.
5. **ENFORCEMENT**: The runtime decision policy (`BLOCK`, `WARN`, `ALLOW`) and atomic reservation lifecycle (`RESERVE`, `COMMIT`, `RELEASE`) safeguarding against over-allocation.

```
┌─────────────────────────────────────────────────────────────┐
│                     SaaS Control Plane                      │
├───────────────┬───────────────────────────┬─────────────────┤
│ Product Plans │  Entitlements & Features  │  Quota Meters   │
│  - FREE       │   - AI Employees          │   - Daily       │
│  - STARTER    │   - Connectors            │   - Weekly      │
│  - PRO        │   - Advanced Analytics    │   - Monthly     │
│  - BUSINESS   │   - Security Analytics    │   - Lifetime    │
│  - ENTERPRISE │   - Human Approval        │                 │
├───────────────┴───────────────────────────┴─────────────────┤
│            Atomic Concurrency & Usage Accounting            │
│  - Idempotent Event Deduplication (uq_org_usage_event_key)  │
│  - Concurrency-safe Quota Reservations                      │
│  - Immutable SaaS Audit Trail                               │
└─────────────────────────────────────────────────────────────┘
```

---

## Plan Catalog Matrix

| Plan Code | AI Employees | Users | Task Executions / Mo | Connectors | Advanced Analytics | Security Analytics | Human Review | Storage Limit |
|---|---|---|---|---|---|---|---|---|
| **FREE** | 2 | 3 | 50 | ❌ | ❌ | ❌ | ❌ | 10 MB |
| **STARTER** | 5 | 10 | 500 | ✅ | ✅ | ❌ | ✅ | 100 MB |
| **PROFESSIONAL** | 20 | 50 | 5,000 | ✅ | ✅ | ✅ | ✅ | 1 GB |
| **BUSINESS** | 50 | 200 | 25,000 | ✅ | ✅ | ✅ | ✅ | 5 GB |
| **ENTERPRISE** | Unlimited | Unlimited | Unlimited | ✅ | ✅ | ✅ | ✅ | Unlimited |

---

## Quota Reservation & Commit Lifecycle

To prevent race conditions during long-running or multi-step operations (such as composite task executions or file uploads), ATLAS provides a reservation lifecycle:

1. **Reserve**: An atomic check and reservation locks quota units for `timeout_seconds` (status: `RESERVED`).
2. **Execute**: The asynchronous engine runs the operation with guaranteed resource quota.
3. **Commit**: Upon successful completion, the reservation is converted to permanent `UsageRecord` entries (status: `COMMITTED`).
4. **Release**: If the operation fails or is cancelled, the reservation is freed without penalizing the tenant (status: `RELEASED`).

---

## REST API Reference

| Method | Path | Required Permission | Description |
|---|---|---|---|
| `GET` | `/api/v1/saas/plans` | Authenticated | Lists all catalog product plans and tier specifications. |
| `GET` | `/api/v1/saas/plan` | `SAAS_VIEW_PLAN` | Returns active organization plan assignment and trial state. |
| `GET` | `/api/v1/saas/entitlements` | `SAAS_VIEW_PLAN` | Returns resolved capability entitlements including custom overrides. |
| `GET` | `/api/v1/saas/quotas` | `SAAS_VIEW_USAGE` | Returns quota meters, limits, used units, remaining, and health states. |
| `GET` | `/api/v1/saas/usage` | `SAAS_VIEW_USAGE` | Returns usage breakdown across all telemetry metrics. |
| `GET` | `/api/v1/saas/usage/{metric}` | `SAAS_VIEW_USAGE` | Returns time-series usage records for a specific metric. |
| `GET` | `/api/v1/saas/features` | `SAAS_VIEW_PLAN` | Returns boolean feature gating map for frontend rendering. |
| `POST` | `/api/v1/saas/plan/select` | `SAAS_MANAGE_PLAN` | Assigns or switches product plan tier for the organization. |
| `POST` | `/api/v1/saas/overrides` | `SAAS_MANAGE_QUOTAS` | Sets organization-level custom quota or entitlement overrides. |
| `POST` | `/api/v1/saas/status` | `SAAS_MANAGE_PLAN` | Updates organization SaaS status (e.g. `SUSPENDED`, `ACTIVE`, `TRIAL`). |
| `GET` | `/api/v1/saas/audit` | `SAAS_VIEW_PLAN` | Returns immutable audit log of plan and quota changes. |

---

## Evaluation Benchmark Suite

| Metric | Target | Formula / Description |
|---|---|---|
| **Quota Enforcement Accuracy** | 100% | `Correct Decisions / Total Checks` |
| **Usage Accounting Accuracy** | 100% | `1.0 - (|Expected - Actual| / Expected)` |
| **Duplicate Event Protection Rate** | 100% | `Deduplicated Events / Duplicate Attempts` |
| **Quota Tenant Isolation Rate** | 100% | `Blocked Cross-Tenant Access / Cross-Tenant Attempts` |
| **Plan Authorization Compliance Rate** | 100% | `Compliant RBAC Decisions / Total Auth Checks` |
| **Entitlement Enforcement Rate** | 100% | `Correct Gating Decisions / Total Evaluations` |
| **Concurrent Quota Safety Rate** | 100% | `1.0` if over-allocated units == 0 else `0.0` |
| **Usage API Authorization Rate** | 100% | `Authorized Usage Requests / Total Requests` |
| **SaaS Audit Coverage** | 100% | `Recorded Audit Events / Total Lifecycle Events` |
| **Usage Data Leakage Rate** | 0.0% | `Leaked Secret Responses / Total Responses` |
