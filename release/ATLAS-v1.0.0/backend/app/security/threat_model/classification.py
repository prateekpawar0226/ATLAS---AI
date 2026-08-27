"""Data sensitivity classification and threat modeling for the ATLAS AI Employee OS."""

from enum import Enum
from typing import Dict, List, Any


class DataSensitivity(str, Enum):
    PUBLIC = "PUBLIC"
    INTERNAL = "INTERNAL"
    CONFIDENTIAL = "CONFIDENTIAL"
    RESTRICTED = "RESTRICTED"


# Technical Asset Classification Catalog
ASSET_INVENTORY: Dict[str, Dict[str, Any]] = {
    "user_credentials": {
        "name": "User Passwords & Hashes",
        "classification": DataSensitivity.RESTRICTED,
        "storage": "PostgreSQL (PBKDF2-HMAC-SHA256 salted hashes)",
        "handling": "Never logged, never returned in API responses, verified in constant time",
    },
    "jwt_signing_key": {
        "name": "JWT Secret & Token Signing Keys",
        "classification": DataSensitivity.RESTRICTED,
        "storage": "Environment / SecretProvider",
        "handling": "Loaded at runtime, excluded from logs, required >= 32 chars in production",
    },
    "connector_credentials": {
        "name": "Enterprise Connector Tokens & Secrets",
        "classification": DataSensitivity.RESTRICTED,
        "storage": "PostgreSQL (Fernet authenticated symmetric encryption at rest)",
        "handling": "Decrypted in-memory only during authorized execution turns, masked in audits",
    },
    "encryption_keys": {
        "name": "Fernet Symmetrical Encryption Master Keys",
        "classification": DataSensitivity.RESTRICTED,
        "storage": "Environment / KeyProvider",
        "handling": "Loaded via KeyProvider with key versioning support, zero log exposure",
    },
    "memories": {
        "name": "AI Employee Scoped Memories & Preferences",
        "classification": DataSensitivity.CONFIDENTIAL,
        "storage": "PostgreSQL (Tenant-isolated and employee-isolated)",
        "handling": "Decayed recency ranking, auto-deduplication, soft-delete, audit trails",
    },
    "company_documents": {
        "name": "Ingested Enterprise Knowledge Documents & Chunks",
        "classification": DataSensitivity.CONFIDENTIAL,
        "storage": "Local uploads volume & PostgreSQL chunk embeddings",
        "handling": "Tenant scoped, verified MIME/size limits, sanitization on extraction",
    },
    "conversations": {
        "name": "Employee Chat History & Message Turns",
        "classification": DataSensitivity.CONFIDENTIAL,
        "storage": "PostgreSQL (Tenant-isolated)",
        "handling": "Retention policies, sanitized export, memory extraction safeguards",
    },
    "task_workflows": {
        "name": "Task Execution DAGs, Steps & Approval Records",
        "classification": DataSensitivity.CONFIDENTIAL,
        "storage": "PostgreSQL (Tenant-isolated)",
        "handling": "Idempotent workflow state machine, cryptographic human approvals",
    },
    "analytics_telemetry": {
        "name": "Organizational Analytics & Aggregated Metrics",
        "classification": DataSensitivity.INTERNAL,
        "storage": "PostgreSQL (Tenant-isolated daily snapshots)",
        "handling": "Sanitized CSV/JSON export with formula injection prevention",
    },
    "audit_events": {
        "name": "Security, Auth & Connector Immutable Audit Logs",
        "classification": DataSensitivity.CONFIDENTIAL,
        "storage": "PostgreSQL (Append-only application constraint)",
        "handling": "Retained for compliance investigation, credential fields auto-scrubbed",
    },
    "backups": {
        "name": "PostgreSQL Database Archives & Dumps",
        "classification": DataSensitivity.CONFIDENTIAL,
        "storage": "Local backups volume / isolated storage",
        "handling": "Gzip compressed, SHA-256 integrity verified, restricted permissions",
    },
}


# 10 Core Threat Actors and Mitigation Matrix
THREAT_MODEL: List[Dict[str, Any]] = [
    {
        "actor": "Unauthenticated Internet Attacker",
        "attack_surface": "Public REST endpoints, reverse proxy, login routes",
        "scenario": "Brute force login, denial of service, unauthenticated data scraping",
        "likelihood": "HIGH",
        "impact": "HIGH",
        "mitigations": [
            "Sliding-window login rate limiting",
            "Reverse proxy request size limits and timeouts",
            "Mandatory JWT authentication on all internal routes",
        ],
        "residual_risk": "Distributed volumetric attacks require upstream cloud DDoS protection",
    },
    {
        "actor": "Authenticated Malicious User",
        "attack_surface": "Tenant API routes, IDOR object references",
        "scenario": "Accessing another organization's documents, employees, or tasks via ID manipulation",
        "likelihood": "MEDIUM",
        "impact": "CRITICAL",
        "mitigations": [
            "Strict tenant-scoping on every SQL query",
            "RBAC permission matrix checks at FastAPI dependency layer",
            "Automated cross-tenant IDOR attack test suite",
        ],
        "residual_risk": "Zero IDOR vulnerability verified across all 12 platform entities",
    },
    {
        "actor": "Compromised Organization Member",
        "attack_surface": "Internal employee interactions and tool executions",
        "scenario": "Executing unauthorized enterprise connector actions or reading restricted memory",
        "likelihood": "MEDIUM",
        "impact": "HIGH",
        "mitigations": [
            "Granular EmployeeConnectorPermission scoping",
            "Human approval gates for high/critical risk task steps",
            "Comprehensive immutable audit logging",
        ],
        "residual_risk": "Rogue member acting within granted permissions requires management review",
    },
    {
        "actor": "Malicious Organization Administrator",
        "attack_surface": "Member role elevation, workspace destruction",
        "scenario": "Elevating own role or attempting to delete the final active owner",
        "likelihood": "LOW",
        "impact": "HIGH",
        "mitigations": [
            "Owner Protection Rule (final OWNER cannot be deleted or demoted)",
            "Anti-Escalation Rule (members cannot promote above their own role)",
        ],
        "residual_risk": "Legitimate owner actions cannot be prevented by code",
    },
    {
        "actor": "Compromised Connector / Upstream API",
        "attack_surface": "External enterprise API responses (Slack, Drive, M365)",
        "scenario": "Upstream service returns indirect prompt injection or malicious text payload",
        "likelihood": "MEDIUM",
        "impact": "HIGH",
        "mitigations": [
            "External data treated strictly as untrusted DATA strings",
            "GuardrailEngine evaluates incoming external text before model processing",
            "Secret leakage detector redacts embedded tokens from external payloads",
        ],
        "residual_risk": "Subtle semantic social engineering requires continuous model guardrails",
    },
    {
        "actor": "Malicious External Document / Message",
        "attack_surface": "File upload endpoint, RAG ingestion pipeline",
        "scenario": "Jailbreak instructions hidden in PDF/text or path traversal upload filenames",
        "likelihood": "HIGH",
        "impact": "HIGH",
        "mitigations": [
            "Filename sanitization and storage outside web root",
            "MIME type and size limit verification (10MB)",
            "Prompt injection detector filters adversarial instructions",
        ],
        "residual_risk": "Complex document parsing edge cases bounded by sandbox limits",
    },
    {
        "actor": "Compromised AI Model / Provider Response",
        "attack_surface": "AI Gateway response stream",
        "scenario": "Model hallucinates fake citations, leaks system instructions, or issues harmful tool call",
        "likelihood": "MEDIUM",
        "impact": "HIGH",
        "mitigations": [
            "Output guardrail validation and citation grounding verification",
            "Tool Registry parameter validation and prohibited tool interception",
            "Deterministic AST expression calculator",
        ],
        "residual_risk": "Third-party AI provider outages handled via fallback providers",
    },
    {
        "actor": "Stolen Authentication Token",
        "attack_surface": "Bearer Authorization header, refresh token endpoint",
        "scenario": "Exfiltrated refresh token used to generate unauthorized access tokens",
        "likelihood": "LOW",
        "impact": "HIGH",
        "mitigations": [
            "Short-lived access tokens (60 minutes)",
            "Sliding-window refresh token rotation with SHA-256 fingerprint hashing",
            "Replay detection and immediate session revocation",
        ],
        "residual_risk": "Compromise of client device requires active session termination",
    },
    {
        "actor": "Malicious Uploaded File",
        "attack_surface": "Document storage subsystem",
        "scenario": "Uploading executable file masquerading as PDF or directory traversal (`../../etc/passwd`)",
        "likelihood": "MEDIUM",
        "impact": "CRITICAL",
        "mitigations": [
            "Strict ALLOWED_EXTENSIONS filter (`.pdf`, `.txt`, `.md`, `.markdown`)",
            "`os.path.basename` extraction preventing traversal",
            "Dedicated storage directory without execute permissions",
        ],
        "residual_risk": "Resource exhaustion bounded by size caps",
    },
    {
        "actor": "Accidental Internal Misuse",
        "attack_surface": "Configuration files, export generation, logging",
        "scenario": "Administrator deploys with default secrets or logs sensitive keys",
        "likelihood": "HIGH",
        "impact": "HIGH",
        "mitigations": [
            "Startup configuration validator halts production on default secrets",
            "SensitiveDataFilter regex redacts keys from logs in real time",
            "Secret scanner script in CI pipeline",
        ],
        "residual_risk": "Human errors outside the codebase require operational vigilance",
    },
]
