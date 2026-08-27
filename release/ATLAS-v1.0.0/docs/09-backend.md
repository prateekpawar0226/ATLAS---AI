# ATLAS — Backend Specification
Version: 0.13.0

## Technology Stack
- **Framework**: FastAPI (Python 3.13)
- **Validation & Schemas**: Pydantic v2
- **ORM & Database**: SQLAlchemy 2.0 & PostgreSQL 16 (with SQLite for fast in-memory testing)
- **Database Migrations**: Alembic
- **Testing**: pytest & pytest-mock (406 automated tests)
- **Authentication & Cryptography**: PBKDF2-HMAC-SHA256 password hashing, RFC 7519 HMAC-SHA256 JWTs, Fernet authenticated symmetric encryption at rest (`cryptography`)
- **Operations & Security**: Startup configuration validation, JSON structured logging with regex secret redaction, correlation IDs, liveness/readiness probes, SHA-256 verified backups.

## API Routes & Endpoints
- `/health/live`: Process liveness probe (independent of external dependencies).
- `/health/ready`: Service readiness probe (checks PostgreSQL connectivity & storage health).
- `/health`: System status, environment, and database round-trip latency.
- `/api/v1/observability/devops`: Real-time in-memory request metrics, pool stats, and storage capacity.
- `/api/v1/auth`: Registration, login, token refresh, logout, `/me` profile.
- `/api/v1/users`: Profile updates.
- `/api/v1/organizations`: Multi-tenant organization CRUD, member invitations, RBAC assignments.
- `/api/v1/saas`: Product plan catalog, active plan, entitlements, period quotas, usage tracking, and audit log.
- `/api/v1/analytics`: Overview, employee rankings, workflow hotspots, tool telemetry, insights, and data exports.
- `/api/v1/connectors`: Enterprise connector catalog, connections, OAuth callbacks, and audit trails.
- `/api/v1/employees`: AI employee lifecycle management (tenant-scoped).
- `/api/v1/conversations`: Chat sessions and message turns (tenant-scoped).
- `/api/v1/knowledge`: Document ingestion, chunking, and semantic retrieval (tenant-scoped).
- `/api/v1/tools`: Deterministic tool execution and auditing.
- `/api/v1/evaluations`: Regression evaluation runs and accuracy benchmarks.
- `/api/v1/observability`: Request latency, error metrics, and tool telemetry.
- `/api/v1/memories`: Explicit/implicit memory extraction, retrieval, and cleanup (tenant-scoped).
- `/api/v1/tasks`: Task planning, workflow orchestration, and human approvals (tenant-scoped).
- `/api/v1/guardrails`: Prompt injection detection, secret redaction, and safety telemetry (tenant-scoped).
- `/api/v1/reviews`: Human review queue for high-risk operations (tenant-scoped).


## Service Layer Architecture
- `ConnectorService`: Manages connection lifecycle, Fernet credential encryption/decryption, employee permissions, and capability execution dispatching.
- `ConnectorAuditService`: Records immutable, sanitized audit records for all external actions.
- `OAuthStateManager`: Cryptographic token generation, CSRF state verification, and redirect validation.
- `AuthService`: Registration, login, token refresh rotation, and session termination.
- `OrganizationService`: Multi-tenant organization CRUD and boundary enforcement.
- `MembershipService`: Team member invitations, RBAC role mutations, and owner safety.
- `EmployeeService`: AI employee lifecycle management with organization scoping.
- `ConversationService`: Multi-turn conversational state and memory injection.
- `DocumentService` & `RetrievalService`: Document chunking, embedding, and tenant-scoped RAG.
- `TaskService`: Multi-step DAG workflow planning, state machine execution, and approval gates.
- `MemoryService`: Semantic memory retrieval, deduplication, and lifecycle auditing.
- `GuardrailService`: Input/output safety validation, risk assessment, and review routing.
