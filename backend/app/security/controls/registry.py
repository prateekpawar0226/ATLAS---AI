"""Security control registry catalog and deterministic seeding."""

from typing import List, Dict, Any
from sqlalchemy.orm import Session
from app.models.security import SecurityControl

DEFAULT_CONTROLS: List[Dict[str, Any]] = [
    # 1. Identity & Authentication (ID-xx)
    {"control_id": "ID-01", "category": "IDENTITY", "title": "Salted Password Hashing", "description": "PBKDF2-HMAC-SHA256 with 100,000 iterations and random 16-byte salt per user", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/auth/password.py"},
    {"control_id": "ID-02", "category": "IDENTITY", "title": "Access Token Expiration", "description": "Signed RFC 7519 JWT access tokens expiring in 60 minutes", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/auth/tokens.py"},
    {"control_id": "ID-03", "category": "IDENTITY", "title": "Refresh Token Rotation", "description": "Sliding-window single-use refresh token rotation with SHA-256 fingerprint hashing", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/auth/tokens.py"},
    {"control_id": "ID-04", "category": "IDENTITY", "title": "Login Rate Limiting", "description": "Sliding-window brute-force login attack rate limiter (10 attempts / 60s)", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/api/v1/endpoints/auth.py"},
    {"control_id": "ID-05", "category": "IDENTITY", "title": "Suspended User Invalidation", "description": "Active user and membership status verification on every authenticated request", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/auth/dependencies.py"},

    # 2. Access Control & Authorization (AC-xx)
    {"control_id": "AC-01", "category": "ACCESS", "title": "Role-Based Access Control", "description": "Granular typed permission checks across OWNER, ADMIN, MEMBER, and VIEWER roles", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/auth/permissions.py"},
    {"control_id": "AC-02", "category": "ACCESS", "title": "Owner Protection Rule", "description": "Organization cannot delete or demote its final active OWNER", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/services/membership_service.py"},
    {"control_id": "AC-03", "category": "ACCESS", "title": "Anti-Escalation Enforcement", "description": "Members cannot elevate own role or invite users with higher privileges", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/services/membership_service.py"},
    {"control_id": "AC-04", "category": "ACCESS", "title": "Self-Service Session Revocation", "description": "Users can view active sessions and immediately invalidate tokens", "implementation_status": "IMPLEMENTED", "severity_if_missing": "MEDIUM", "evidence_reference": "backend/app/api/v1/endpoints/security.py"},

    # 3. Tenant Isolation & IDOR Defense (TI-xx)
    {"control_id": "TI-01", "category": "TENANT_ISOLATION", "title": "Database Query Tenant Scoping", "description": "Universal tenant filtering by active organization_id on all entity queries", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/services/"},
    {"control_id": "TI-02", "category": "TENANT_ISOLATION", "title": "Cross-Tenant IDOR Defense", "description": "Direct object reference manipulation strictly blocked with 404/403 across all entities", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "tests/test_tenant_isolation.py"},
    {"control_id": "TI-03", "category": "TENANT_ISOLATION", "title": "Memory Tenant Isolation", "description": "AI memory retrieval strictly filters by tenant organization and assigned employee", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/services/memory_service.py"},
    {"control_id": "TI-04", "category": "TENANT_ISOLATION", "title": "Connector Tenant Scoping", "description": "Enterprise connectors and credentials strictly bound to owning organization", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/connectors/service.py"},

    # 4. Data Protection & Encryption (DP-xx)
    {"control_id": "DP-01", "category": "DATA_PROTECTION", "title": "Credential Encryption at Rest", "description": "Fernet AES-128-CBC + HMAC-SHA256 authenticated symmetric encryption for credentials", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/connectors/crypto.py"},
    {"control_id": "DP-02", "category": "DATA_PROTECTION", "title": "Key Rotation Abstraction", "description": "KeyProvider supporting active key versioning and multi-key decryption fallback", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/security/encryption/"},
    {"control_id": "DP-03", "category": "DATA_PROTECTION", "title": "CSV Formula Injection Defense", "description": "Escapes leading formula trigger characters (=, +, -, @) during tabular export", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/privacy/csv_sanitizer.py"},
    {"control_id": "DP-04", "category": "DATA_PROTECTION", "title": "Secret Redaction in Logs", "description": "Real-time regex filter redacting API keys, Bearer tokens, passwords, and private keys", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/core/logging.py"},

    # 5. AI Safety & Reliability (AI-xx)
    {"control_id": "AI-01", "category": "AI_SAFETY", "title": "Prompt Injection Detection", "description": "Threat-categorized regex & semantic heuristics intercepting instruction overrides", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/guardrails/injection_detector.py"},
    {"control_id": "AI-02", "category": "AI_SAFETY", "title": "Grounding & Citation Provenance", "description": "RAG responses verified against retrieved chunk provenance and similarity scores", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/guardrails/grounding_validator.py"},
    {"control_id": "AI-03", "category": "AI_SAFETY", "title": "Human Review Routing", "description": "High-risk model actions and prompt injections routed to human review queue", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/guardrails/review_service.py"},
    {"control_id": "AI-04", "category": "AI_SAFETY", "title": "Safe AST Tool Calculator", "description": "Mathematical expression evaluator using AST parsing without eval()", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/tools/calculator.py"},

    # 6. Enterprise Connector Security (CS-xx)
    {"control_id": "CS-01", "category": "CONNECTOR_SECURITY", "title": "Granular Capability Scoping", "description": "Explicit employee capability grants scoping external actions per employee", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/connectors/service.py"},
    {"control_id": "CS-02", "category": "CONNECTOR_SECURITY", "title": "OAuth CSRF & State Verification", "description": "Cryptographic short-lived state tokens preventing OAuth replay and redirect attacks", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/connectors/oauth.py"},
    {"control_id": "CS-03", "category": "CONNECTOR_SECURITY", "title": "External Untrusted Data Isolation", "description": "Connector data treated strictly as DATA strings to prevent indirect injection", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/guardrails/engine.py"},

    # 7. Audit & Logging (LOG-xx)
    {"control_id": "LOG-01", "category": "LOGGING", "title": "Structured JSON Application Logging", "description": "Standardized JSON logs with timestamps, levels, service, and request_id", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/core/logging.py"},
    {"control_id": "LOG-02", "category": "LOGGING", "title": "Request Correlation ID Tracing", "description": "End-to-end X-Request-ID propagation across HTTP, workflows, and audit events", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/middleware/correlation.py"},
    {"control_id": "LOG-03", "category": "LOGGING", "title": "Immutable Audit Events", "description": "Application-enforced append-only audit tables with sanitized payloads", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/models/auth_audit.py"},

    # 8. Backup & Disaster Recovery (DR-xx)
    {"control_id": "DR-01", "category": "BACKUP", "title": "Automated Compressed Backups", "description": "Gzip compressed database backups with timestamping and SHA-256 digests", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/core/backup.py"},
    {"control_id": "DR-02", "category": "BACKUP", "title": "Backup Retention Pruning", "description": "Configurable retention window with strict preservation of latest valid backup", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/core/backup.py"},
    {"control_id": "DR-03", "category": "RECOVERY", "title": "Deterministic Restore Procedure", "description": "Decompression verification and automated SQL restore script", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "scripts/restore.py"},

    # 9. Privacy & Data Governance (PR-xx)
    {"control_id": "PR-01", "category": "PRIVACY", "title": "Configurable Data Retention", "description": "Tenant retention limits for conversations, memories, and analytics", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/privacy/retention.py"},
    {"control_id": "PR-02", "category": "PRIVACY", "title": "Customer Data Portability Export", "description": "Structured JSON archive export omitting credentials and security tokens", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/privacy/export.py"},
    {"control_id": "PR-03", "category": "PRIVACY", "title": "Right-to-Erasure Workflow", "description": "Tenant data deletion lifecycle tracking with audit log protection", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/privacy/service.py"},

    # 10. DevOps & Container Security (DEV-xx)
    {"control_id": "DEV-01", "category": "DEVOPS", "title": "Non-Root Container Execution", "description": "Docker images run strictly under non-privileged system user (appuser)", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/Dockerfile"},
    {"control_id": "DEV-02", "category": "DEVOPS", "title": "Startup Configuration Validation", "description": "Fail-fast validation rejecting DEBUG=True and default secrets in production", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "backend/app/core/config_validator.py"},
    {"control_id": "DEV-03", "category": "DEVOPS", "title": "HTTP Security Response Headers", "description": "Nosniff, frame protection, strict referrer, and HSTS response headers", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/middleware/security_headers.py"},
    {"control_id": "DEV-04", "category": "DEVOPS", "title": "CI Secret Leakage Scanner", "description": "Automated repository secret scanning step in GitHub Actions pipeline", "implementation_status": "IMPLEMENTED", "severity_if_missing": "CRITICAL", "evidence_reference": "scripts/secret_scan.py"},
    {"control_id": "DEV-05", "category": "DEVOPS", "title": "Liveness and Readiness Probes", "description": "Separate /health/live and /health/ready endpoints for graceful container management", "implementation_status": "IMPLEMENTED", "severity_if_missing": "HIGH", "evidence_reference": "backend/app/api/v1/endpoints/health.py"},
]


def seed_default_security_controls(db: Session) -> int:
    """Idempotently populates default security controls into the database."""
    seeded = 0
    for item in DEFAULT_CONTROLS:
        existing = db.query(SecurityControl).filter(SecurityControl.control_id == item["control_id"]).first()
        if not existing:
            ctrl = SecurityControl(
                control_id=item["control_id"],
                category=item["category"],
                title=item["title"],
                description=item["description"],
                implementation_status=item["implementation_status"],
                evidence_reference=item.get("evidence_reference"),
                owner_role=item.get("owner_role", "ADMIN"),
                severity_if_missing=item.get("severity_if_missing", "HIGH"),
            )
            db.add(ctrl)
            seeded += 1
    if seeded > 0:
        db.commit()
    return seeded
