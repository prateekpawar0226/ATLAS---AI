# ATLAS — Security, Identity, Multi-Tenancy & Connector Protection
Version: 0.10.0

## Core Security Principles
- Strict multi-tenant data isolation & IDOR defense across all resources and connectors
- Role-Based Access Control (RBAC) with granular, typed permissions (`OWNER`, `ADMIN`, `MEMBER`, `VIEWER`)
- Symmetrically encrypted credentials at rest (Fernet AES-128-CBC + HMAC-SHA256 authenticated encryption)
- Untrusted external data isolation: external text cannot hijack AI instructions or bypass guardrails
- Defense-in-depth authorization checks at FastAPI dependency and database service layers
- Zero plaintext credentials or sensitive tokens in logs or responses
- Cryptographically strong password hashing (PBKDF2-HMAC-SHA256, 100,000 iterations)
- Short-lived signed JWT access tokens and revocable refresh tokens with sliding-window rotation
- Sliding-window rate limiting for brute-force login attack defense
- Deterministic AI guardrails, jailbreak interception, secret redaction, and human review queue

## Multi-Tenancy & Tenant Scoping Model
Each organization represents an isolated logical tenant boundary (`Organization`):
1. **User Identity & Multi-Org Memberships**:
   - `User`: Global user entity with unique lowercase email and salted PBKDF2 hash.
   - `Membership`: Associates a `User` with an `Organization` under a specific `Role` (`OWNER`, `ADMIN`, `MEMBER`, `VIEWER`).
2. **Tenant Scoping on All Resources**:
   - `Employee`, `Conversation`, `Document`, `Memory`, `Task`, `GuardrailEvent`, `ReviewRequest`, `ConnectorConnection`, `EmployeeConnectorPermission`, and `ConnectorAuditEvent` models strictly store and enforce `organization_id`.
   - All database queries filter by active `organization_id`.
3. **Cross-Tenant Attack (IDOR) Defense**:
   - Attempting to view, modify, health-check, or execute a connector belonging to Organization B while authenticated under Organization A strictly returns `404 Not Found` or `403 Forbidden`.

## Enterprise Connector Security Model (Phase 10)
1. **Credential Authenticated Encryption at Rest**:
   - Connector access tokens, refresh tokens, and client secrets are symmetrically encrypted using Fernet (`AES-128-CBC` with `HMAC-SHA256` integrity verification).
   - Encryption key is derived from `CONNECTOR_ENCRYPTION_KEY`.
   - Raw credentials are never serialized in API responses (`ConnectorConnectionResponse` omits credentials) or stored in database query logs.
2. **Granular Capability-Based Permissions**:
   - Each connector connection defines specific capability boundaries (e.g. `google_drive.files.search`, `slack.messages.search`, `calendar.events.list`).
   - Capabilities must be explicitly assigned to individual AI Employees via `EmployeeConnectorPermission`.
   - Unauthorized or disabled capability executions are strictly blocked before external provider contact.
3. **Untrusted Data & Prompt Injection Defenses**:
   - External documents, emails, and chat messages are treated strictly as untrusted DATA strings.
   - Content is evaluated through `GuardrailEngine` to prevent indirect prompt injection from hijacking agent instructions.
4. **OAuth2 Anti-CSRF & Redirect Protection**:
   - Cryptographically strong, short-lived (10-minute) `state_token` values are stored in `OAuthState`.
   - Replay attacks, expired states, connector type mismatches, and redirect URI tampering are actively rejected.
5. **Sanitized Security Audit Trail**:
   - All connector operations are recorded in `ConnectorAuditEvent`.
   - Metadata is deeply inspected and scrubbed to replace credential keys (`token`, `secret`, `password`, `key`) with `[REDACTED]`.

## DevOps & Infrastructure Security Hardening (Phase 13)
1. **Startup Configuration Validation**:
   - `app.core.config_validator` rejects startup if `DEBUG=True`, weak/default `JWT_SECRET_KEY`, default encryption keys, or wildcard CORS origins (`*`) are detected in production.
   - Validation error messages never print secret values.
2. **Container Defense-in-Depth**:
   - Multi-stage builds remove build-time toolchains from runtime images.
   - Containers run under non-root user `appuser` (UID 1000).
   - Application code is read-only; persistent storage is bound to isolated Docker volumes.
3. **HTTP Security Headers & CORS**:
   - Nginx reverse proxy and FastAPI middleware enforce `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and `HSTS`.
   - Wildcard CORS is strictly blocked in production.
4. **Secret Management & CI Scanning**:
   - `SecretProvider` abstraction isolates runtime credential retrieval.
   - `scripts/secret_scan.py` scans repository files in CI to prevent credential leakage.
5. **Zero Traceback / Internal Leakage**:
   - Standardized API error envelopes prevent Python tracebacks, raw SQL errors, or file paths from escaping to external clients.

## Security Posture, Privacy & Compliance Readiness (Phase 14)
1. **Threat Model & Asset Sensitivity Classification**:
   - Technical assets categorized across 4 sensitivity levels: `PUBLIC`, `INTERNAL`, `CONFIDENTIAL`, `RESTRICTED`.
   - 10 core threat actors cataloged with likelihood, impact, mitigations, and residual risks (`backend/app/security/threat_model/classification.py`).
2. **Deterministic Technical Security Posture Score**:
   - Automated scoring engine (0–100 scale) calculating control coverage and finding deductions across 50 technical security controls.
   - Prominent non-certification disclaimer: technical controls readiness only; does not claim formal legal or regulatory accreditation.
3. **Multi-Version Key Rotation Architecture**:
   - `KeyProvider` and `KeyRotationService` support version-prefixed ciphertexts (`v1:<token>`), automatic multi-key fallback decryption, and zero-downtime key rotation.
4. **CSV & Spreadsheet Formula Injection Defense**:
   - Formula triggers (`=`, `+`, `-`, `@`, `\t`, `\r`) sanitized by prepending single quotes (`'`) across all exported CSV and tabular records.
5. **Customer Data Portability & Minimization**:
   - Full structured JSON export of organization resources omitting password hashes, refresh tokens, connector credentials, and internal keys (`OrganizationDataExportService`).
   - Configurable automated retention pruning for chat conversations, memory soft-deletion, and analytics telemetry.
   - Right-to-erasure deletion request workflow with operator grace periods.

