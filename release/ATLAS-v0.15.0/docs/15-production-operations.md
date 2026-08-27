# ATLAS Phase 13 — Production Infrastructure & Operations Guide

## 1. Executive Overview

Phase 13 establishes the production operations, configuration hardening, disaster recovery, observability, and containerization architecture of the **ATLAS AI Employee Operating System**. ATLAS adheres strictly to a **hardened modular monolith** pattern designed for deterministic reproducibility on local student hardware as well as small-scale cloud infrastructure without requiring paid SaaS monitoring or complex distributed orchestrators.

---

## 2. Environment Architecture & Profiles

ATLAS defines four standardized runtime environment profiles:

| Profile | Purpose | `DEBUG` Mode | Secrets Policy | CORS Policy | Database Engine |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DEVELOPMENT` | Local dev with hot-reloading | Enabled | Dev fallback keys permitted | Localhost allowed | PostgreSQL or SQLite |
| `TEST` | Isolated automated test suites | Disabled | Ephemeral mock keys | Isolated TestClient | In-memory SQLite / Test DB |
| `STAGING` | Pre-production validation | Disabled | Non-default secrets enforced | Staging domain only | PostgreSQL |
| `PRODUCTION` | Live customer deployment | Disabled (Strict) | Strong random secrets ($\ge 32$ chars) | Explicit domains (No wildcard `*`) | PostgreSQL (Strict) |

### Configuration Validation (`app.core.config_validator`)
Startup enforces strict validation rules:
- **Fail-Fast**: Invalid production configurations abort container startup immediately.
- **Redaction**: Secret values are never exposed or printed in validation error output.
- **Wildcard Prohibition**: Wildcard CORS (`*`) and localhost domains are rejected in production.

---

## 3. Secret Management Abstraction

ATLAS decouples credential access from global environment reading via the `SecretProvider` interface:

```
[Business Domain Services]
           │
           ▼
  [SecretProvider API]
           │
           ▼
[EnvironmentSecretProvider] ──► (Future Cloud KMS / Vault Provider)
```

- **Base Class**: `backend/app/security/secrets/base.py` (`SecretProvider`)
- **Default Implementation**: `backend/app/security/secrets/env_provider.py` (`EnvironmentSecretProvider`)
- **Factory Accessor**: `app.security.secrets.get_secret_provider()`

---

## 4. Container Architecture & Security

### Multi-Stage Hardened Dockerfiles
1. **Backend (`backend/Dockerfile`)**:
   - **Builder Stage**: Installs compilation dependencies (`gcc`, `libpq-dev`) and installs Python wheels.
   - **Runtime Stage**: Copies dependencies from builder onto `python:3.13-slim`.
   - **Non-Root Execution**: Runs under system user `appuser` (UID 1000).
   - **Read-Only App & Writable Volumes**: `/app` application directory is read-only; `/app/data/uploads` and `/app/data/backups` are mounted to isolated volumes.
   - **Liveness Probe**: `HEALTHCHECK` queries `/health/live` to avoid killing the container during temporary database reconnects.

2. **Frontend (`frontend/Dockerfile`)**:
   - **Builder Stage**: `node:20-alpine` runs `npm run build`.
   - **Runtime Stage**: `nginx:alpine` unprivileged container delivering pre-rendered static assets.

3. **Reverse Proxy (`docker/nginx/nginx.conf`)**:
   - HTTP/HTTPS termination, request buffering (25MB limit), and gzip compression.
   - Security headers injection (`CSP`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, `HSTS`).

---

## 5. Health Probes & Lifecycle

| Endpoint | Probe Type | Scope | Database Dependency | Expected Status |
| :--- | :--- | :--- | :--- | :--- |
| `GET /health/live` | Liveness | Verifies Python process is alive | **None** | `200 OK` |
| `GET /health/ready` | Readiness | Verifies DB connectivity & storage | **Yes** (PostgreSQL) | `200 OK` / `503 Unavailable` |
| `GET /health` | Full Health | System status & database latency | **Yes** | `200 OK` |

- **Graceful Startup**: Validates settings before opening ports.
- **Graceful Shutdown**: Drains in-flight requests, flushes logs, and closes SQLAlchemy connection pools cleanly.

---

## 6. Database Migrations, Backups & Disaster Recovery

### Explicit Migration Workflow
Production schema updates must never be executed automatically on web container boot:
```bash
# Explicit migration execution
alembic upgrade head
```

### Automated Backup & Retention (`scripts/backup.py`)
- **Backup Engine**: `app.core.backup.create_database_backup()`
- **Compression**: Automatic `gzip` compression (`.sql.gz`).
- **Integrity Verification**: Generates SHA-256 checksum and `.manifest.json`.
- **Retention Pruning**: `prune_backups(retention_days=30)` deletes older archives while strictly preserving the newest valid backup.

### Restore Procedure (`scripts/restore.py`)
```bash
python scripts/restore.py data/backups/atlas_backup_20260818_160000.sql.gz
```

### Disaster Recovery Targets (Small-Scale Deployment)
- **RPO (Recovery Point Objective)**: $\le 24$ hours (daily backup) or $\le 1$ hour with WAL archiving.
- **RTO (Recovery Time Objective)**: $\le 15$ minutes (automated uncompress & database reload).

---

## 7. Structured Logging & Observability

### JSON Log Structure
```json
{
  "timestamp": "2026-08-18T16:15:00.000000Z",
  "level": "INFO",
  "logger": "atlas",
  "message": "Task workflow step executed successfully",
  "environment": "production",
  "service": "atlas-backend",
  "request_id": "req_a1b2c3d4e5f6"
}
```

- **Secret Scrubbing**: Automatic regex filter (`SensitiveDataFilter`) redacting Bearer tokens, OpenAI keys (`sk-...`), AWS credentials, and RSA private keys.
- **Correlation ID**: `X-Request-ID` is extracted or generated on entry, bound to `request_id_ctx_var`, and included across logs, error responses, and audit trails.

---

## 8. Operational Metrics & Performance

- **Metrics Collector**: In-memory thread-safe accumulator (`app.observability.metrics.metrics_collector`).
- **Endpoint**: `GET /api/v1/observability/devops` exposing:
  - Total requests and HTTP status breakdown
  - Latency percentiles (P50, P95, Avg)
  - Tool invocations and failures
  - Guardrail blocks and Quota exhaustions
  - Database connection pool utilization
  - Storage & disk capacity

### Performance Baseline Benchmark
- **Test Command**: `python scripts/load_test.py`
- **Measured Throughput**: **169.09 requests/sec**
- **Median Latency (P50)**: **52.53 ms**
- **Tail Latency (P95)**: **103.14 ms**
- **Error Rate**: **0.0%**

---

## 9. Security Attack Matrix Verification

| Attack Vector | Security Control | Verified Result |
| :--- | :--- | :--- |
| Production starts with `DEBUG=True` | `validate_and_enforce_configuration` | Startup rejected (`ValueError`) |
| Production has wildcard CORS `*` | `validate_configuration` | Startup rejected |
| Secrets committed to codebase | `scripts/secret_scan.py` in CI | CI pipeline fails |
| Unauthenticated access to metrics | RBAC & auth dependencies | Access denied (401/403) |
| Database outage during runtime | Liveness vs Readiness split | `/health/live` returns 200, `/health/ready` safely returns 503 |
| Unhandled exception in production | Global exception handler | Clean `INTERNAL_ERROR` envelope with zero traceback leak |
