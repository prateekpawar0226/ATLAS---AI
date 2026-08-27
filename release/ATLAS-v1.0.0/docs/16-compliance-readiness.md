# ATLAS Technical Compliance Readiness Matrix

> [!WARNING]
> **DISCLAIMER & NON-CERTIFICATION NOTICE**
> This document and the ATLAS Technical Security Controls Registry describe technical architecture, software controls, and automated safeguards implemented within the ATLAS AI Employee Operating System codebase.
> **This document does NOT constitute, claim, or imply formal legal, regulatory, or third-party audit certification.**
> ATLAS does NOT claim formal certification under SOC 2, ISO/IEC 27001, GDPR, the Digital Personal Data Protection (DPDP) Act, HIPAA, PCI DSS, or any other standard. Formal compliance requires third-party audits, external attestations, operational governance, and organizational policies beyond technical source code.

---

## 1. Compliance Architecture Overview

The ATLAS Technical Security Posture architecture implements baseline technical controls designed to support future organizational audit readiness. Controls are categorized into 10 families, tracked via `backend/app/models/security.py`, and scored deterministically via the **ATLAS Technical Security Posture Score** algorithm.

### Control Implementation Status Taxonomy
- **`IMPLEMENTED`**: Fully enforced in code, covered by automated unit/integration tests, and active by default.
- **`PARTIALLY_IMPLEMENTED`**: Software mechanism exists; requires operator configuration, custom secrets, or active deployment parameters.
- **`EXTERNAL_PROCESS_REQUIRED`**: Architectural hooks provided, but requires human policy, third-party contracts, physical security, or legal consultation.

---

## 2. Technical Security & Privacy Control Matrix

| Control ID | Category | Control Title | Technical Implementation Reference | Status |
| :--- | :--- | :--- | :--- | :--- |
| **ID-01** | IDENTITY | Password Complexity & PBKDF2 Hashing | `backend/app/auth/password.py` (100k rounds SHA-256) | `IMPLEMENTED` |
| **ID-02** | IDENTITY | Ephemeral JWT Access Tokens | `backend/app/auth/tokens.py` (HMAC-SHA256, 15m expiration) | `IMPLEMENTED` |
| **ID-03** | IDENTITY | Cryptographically Hashed Refresh Tokens | `backend/app/models/refresh_token.py` (SHA-256 fingerprinting) | `IMPLEMENTED` |
| **ID-04** | IDENTITY | Self-Service Session Revocation | `backend/app/api/v1/endpoints/security.py` (`DELETE /sessions`) | `IMPLEMENTED` |
| **ID-05** | IDENTITY | Inactive Account Immediate Lockout | `backend/app/auth/dependencies.py` (Checks `status == 'ACTIVE'`) | `IMPLEMENTED` |
| **AC-01** | ACCESS | Multi-Tenant Role-Based Access Control | `backend/app/auth/permissions.py` (4 roles, 24 permissions) | `IMPLEMENTED` |
| **AC-02** | ACCESS | Granular Permission Dependency Injection | `backend/app/auth/dependencies.py` (`require_permission`) | `IMPLEMENTED` |
| **AC-03** | ACCESS | Context-Aware Tenant Resolution | `backend/app/auth/dependencies.py` (`get_current_org_context`) | `IMPLEMENTED` |
| **TN-01** | TENANT_ISOLATION | Multi-Tenant Database Foreign Key Binding | All models enforce `organization_id` foreign keys | `IMPLEMENTED` |
| **TN-02** | TENANT_ISOLATION | Cross-Tenant Query Filtering & IDOR Defense | `backend/app/services/*.py` (Tenant-scoped queries) | `IMPLEMENTED` |
| **TN-03** | TENANT_ISOLATION | Vector Knowledge Store Namespace Isolation | `backend/app/rag/vector_store.py` (Tenant metadata filtering) | `IMPLEMENTED` |
| **TN-04** | TENANT_ISOLATION | AI Memory Tenant & Employee Scoping | `backend/app/services/memory_service.py` | `IMPLEMENTED` |
| **CR-01** | DATA_PROTECTION | Symmetric Secret Encryption at Rest | `backend/app/core/security.py` (Fernet AES-128-CBC / SHA256 HMAC) | `IMPLEMENTED` |
| **CR-02** | DATA_PROTECTION | Multi-Version Key Rotation Architecture | `backend/app/security/encryption/rotation.py` (`KeyProvider`) | `IMPLEMENTED` |
| **CR-03** | DATA_PROTECTION | Zero-Plaintext Credential Logging | `backend/app/core/logging_config.py` (Automated secret scrub) | `IMPLEMENTED` |
| **CR-04** | DATA_PROTECTION | CSV / Spreadsheet Formula Injection Sanitization | `backend/app/privacy/csv_sanitizer.py` (Escapes `=`, `+`, `-`, `@`) | `IMPLEMENTED` |
| **CR-05** | DATA_PROTECTION | Malicious File & MIME Validation | `backend/app/services/document_service.py` (Magic bytes check) | `IMPLEMENTED` |
| **AI-01** | AI_SAFETY | Adversarial Prompt Injection Guardrail | `backend/app/guardrails/input_guardrail.py` (Heuristics & regex) | `IMPLEMENTED` |
| **AI-02** | AI_SAFETY | Sensitive Credential Output Redaction | `backend/app/guardrails/output_guardrail.py` (Entropy & pattern scrub) | `IMPLEMENTED` |
| **AI-03** | AI_SAFETY | Tool Permission Tiering & Execution Sandbox | `backend/app/tools/permissions.py` (5 permission tiers) | `IMPLEMENTED` |
| **AI-04** | AI_SAFETY | High-Risk Task Human-in-the-Loop Review | `backend/app/guardrails/review_service.py` (Approval workflow) | `IMPLEMENTED` |
| **PR-01** | PRIVACY | Configurable Lifecycle Data Retention | `backend/app/privacy/retention.py` (`apply_retention_policies`) | `IMPLEMENTED` |
| **PR-02** | PRIVACY | Credential-Free Data Portability Export | `backend/app/privacy/export.py` (Structured JSON + SHA-256) | `IMPLEMENTED` |
| **PR-03** | PRIVACY | Right-to-Erasure Workflow & Grace Period | `backend/app/privacy/service.py` (`request_data_deletion`) | `IMPLEMENTED` |
| **PR-04** | PRIVACY | AI Gateway Data Boundary Documentation | Clear disclosure of prompt payload vs excluded credentials | `IMPLEMENTED` |
| **LG-01** | LOGGING | Immutable Structured JSON Security Audit Logs | `backend/app/core/logging_config.py` (RFC-5424 compliant) | `IMPLEMENTED` |
| **LG-02** | LOGGING | Prometheus Metrics & Guardrail Counters | `backend/app/main.py` (`/metrics` telemetry) | `IMPLEMENTED` |
| **LG-03** | LOGGING | Distributed OpenTelemetry Request Tracing | Correlation ID injection on all HTTP requests | `IMPLEMENTED` |
| **DR-01** | BACKUP_RECOVERY | Automated PostgreSQL Backup & SHA-256 Hashing | `scripts/backup.py` (Gzip compression + checksum) | `IMPLEMENTED` |
| **DR-02** | BACKUP_RECOVERY | Automated Backup Integrity Restore Verification | `scripts/restore.py` (Isolated validation restore) | `IMPLEMENTED` |
| **DR-03** | BACKUP_RECOVERY | Retention Pruning for Backup Archives | `scripts/backup.py` (`--retention-days` automated cleanup) | `IMPLEMENTED` |
| **DV-01** | DEVOPS | Production Secret Strength Validation | `backend/app/core/config.py` (Rejects weak keys on startup) | `IMPLEMENTED` |
| **DV-02** | DEVOPS | Automated Pre-Commit Secret Scanner | `scripts/secret_scan.py` (Entropy & regex detection) | `IMPLEMENTED` |
| **DV-03** | DEVOPS | Hardened Docker Multi-Stage Builds | `backend/Dockerfile` (Non-root user `appuser:10001`) | `IMPLEMENTED` |
| **DV-04** | DEVOPS | Security Headers & CORS Lockdown | `backend/app/middleware/security_headers.py` (HSTS, CSP, XFO) | `IMPLEMENTED` |

---

## 3. Posture Calculation Methodology

The **ATLAS Technical Security Posture Score** evaluates technical control coverage deterministically on a 0–100 scale:

$$\text{Base Score} = \frac{\sum_{\text{Implemented}} W_i + 0.5 \times \sum_{\text{Partial}} W_j}{\sum_{\text{All}} W_k} \times 100$$

Where weights are assigned by severity:
- **CRITICAL**: 4.0
- **HIGH**: 3.0
- **MEDIUM**: 2.0
- **LOW**: 1.0

### Open Finding Deductions
- Critical Unmitigated Finding: **-10.0 points**
- High Unmitigated Finding: **-4.0 points**
- Medium Unmitigated Finding: **-1.5 points**

*Note: Authorized `RiskAcceptance` records with active (non-expired) grace periods prevent unmitigated deduction penalties while maintaining audit transparency.*
