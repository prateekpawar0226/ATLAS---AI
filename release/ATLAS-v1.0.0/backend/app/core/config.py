import json
import os
from typing import List, Optional, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Application Meta
    PROJECT_NAME: str = "ATLAS AI Employee OS"
    VERSION: str = "1.0.0"
    RELEASE_CANDIDATE: str = "1.0.0-rc.1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    API_V1_STR: str = "/api/v1"

    # Server Network
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS Configuration
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "https://atlas-ai-vie1.onrender.com",
    ]

    ALLOW_SQLITE_IN_PROD: bool = False
    ALLOW_WILDCARD_CORS: bool = False

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            if v.startswith("[") and v.endswith("]"):
                try:
                    return json.loads(v)
                except json.JSONDecodeError:
                    pass
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, list):
            return v
        return []

    # Database Settings (PostgreSQL)
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "atlas_db"
    DATABASE_URL: Optional[str] = None

    @property
    def sync_database_url(self) -> str:
        """Returns the PostgreSQL/SQLite connection string.
        Uses DATABASE_URL if explicitly provided, otherwise constructs it from components.
        """
        if self.DATABASE_URL:
            # Normalize postgres:// -> postgresql:// for SQLAlchemy compatibility
            if self.DATABASE_URL.startswith("postgres://"):
                return self.DATABASE_URL.replace("postgres://", "postgresql://", 1)
            if self.DATABASE_URL.startswith("sqlite:///./"):
                # Normalize relative SQLite paths to the repository root directory
                core_dir = os.path.dirname(os.path.abspath(__file__))
                app_dir = os.path.dirname(core_dir)
                backend_dir = os.path.dirname(app_dir)
                
                # In Local/Render Native, backend_dir is "backend" so root is one level up.
                # In Docker, backend_dir is "/app" which IS the root.
                if os.path.basename(backend_dir) == "backend":
                    root_dir = os.path.dirname(backend_dir)
                else:
                    root_dir = backend_dir
                    
                db_filename = self.DATABASE_URL[len("sqlite:///./"):]
                abs_db_path = os.path.join(root_dir, db_filename)
                
                # Format for SQLAlchemy (needs 3 slashes on Windows, 4 on Unix)
                # But typically 3 slashes with absolute path works everywhere if we convert to forward slashes
                abs_db_path = abs_db_path.replace("\\", "/")
                # Ensure it starts with a slash if not on Windows (no drive letter)
                if not abs_db_path.startswith("/") and ":" not in abs_db_path:
                    abs_db_path = "/" + abs_db_path
                return f"sqlite:///{abs_db_path}"
            return self.DATABASE_URL
        if (
            self.ENVIRONMENT in {"development", "testing"}
            and self.POSTGRES_SERVER == "localhost"
            and self.POSTGRES_PORT == 5432
            and self.POSTGRES_USER == "postgres"
            and self.POSTGRES_PASSWORD == "postgres"
            and self.POSTGRES_DB == "atlas_db"
        ):
            return "sqlite:///./atlas_dev.db"
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )

    # AI Gateway & LLM Provider Settings
    AI_PROVIDER: str = "openai_compatible"
    AI_API_KEY: Optional[str] = None
    AI_API_KEYS: Optional[str] = None
    AI_MODEL: str = "gpt-4o-mini"
    AI_API_BASE: str = "https://api.openai.com/v1"
    AI_TIMEOUT_SECONDS: float = 30.0

    # Knowledge & RAG Embedding Settings
    EMBEDDING_PROVIDER: str = "openai_compatible"
    EMBEDDING_MODEL: str = "text-embedding-3-small"
    EMBEDDING_API_KEY: Optional[str] = None
    EMBEDDING_API_BASE: str = "https://api.openai.com/v1"
    EMBEDDING_DIMENSION: int = 1536
    EMBEDDING_TIMEOUT_SECONDS: float = 20.0

    # Document Processing & Ingestion Settings
    MAX_UPLOAD_SIZE_BYTES: int = 10 * 1024 * 1024  # 10 MB
    CHUNK_SIZE: int = 500  # Target characters per chunk
    CHUNK_OVERLAP: int = 50  # Overlap characters between chunks
    STORAGE_DIR: str = "data/uploads"
    ALLOWED_EXTENSIONS: List[str] = [".pdf", ".txt", ".md", ".markdown"]

    # Retrieval Settings
    DEFAULT_TOP_K: int = 3
    SIMILARITY_THRESHOLD: float = 0.10

    # Tool System Settings
    MAX_TOOL_CALLS_PER_REQUEST: int = 5
    TOOL_TIMEOUT_SECONDS: float = 10.0
    MAX_TOOL_INPUT_LENGTH: int = 5000
    MAX_TOOL_OUTPUT_LENGTH: int = 20000
    DEFAULT_TIMEZONE: str = "UTC"

    # Evaluation & Observability Settings (Phase 5)
    EVALUATION_TIMEOUT_SECONDS: float = 60.0
    MAX_EVAL_CASES_PER_RUN: int = 100
    OBSERVABILITY_MAX_RECORDS: int = 10000

    # Memory & Context Settings (Phase 6)
    MAX_MEMORIES_PER_REQUEST: int = 5
    MAX_MEMORY_CONTENT_LENGTH: int = 1000
    MAX_MEMORIES_PER_EMPLOYEE: int = 200
    MEMORY_CONFIDENCE_THRESHOLD: float = 0.80
    DEFAULT_USER_SCOPE_ID: str = "default_user"

    # Task & Workflow Settings (Phase 7)
    MAX_TASK_STEPS: int = 20
    MAX_TASK_RETRIES: int = 3
    APPROVAL_EXPIRATION_HOURS: int = 24
    RETRYABLE_ERROR_CATEGORIES: List[str] = ["timeout", "rate_limit", "provider_error"]

    # Guardrails, Safety & Reliability Settings (Phase 8)
    GUARDRAIL_STRICT_MODE: bool = True
    GUARDRAIL_AUTO_REDACT_SECRETS: bool = True
    PROMPT_INJECTION_CONFIDENCE_THRESHOLD: float = 0.70
    REVIEW_EXPIRATION_HOURS: int = 48
    MAX_REVIEW_REQUESTS_PER_EMPLOYEE: int = 100
    RELIABILITY_SCORE_MIN_THRESHOLD: float = 0.60

    # Identity, Multi-Tenancy & Auth Settings (Phase 9)
    JWT_SECRET_KEY: str = "atlas-jwt-secret-key-development-mode-only-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    PASSWORD_MIN_LENGTH: int = 8
    PASSWORD_MAX_LENGTH: int = 128
    AUTH_RATE_LIMIT_LOGIN_MAX_ATTEMPTS: int = 10
    AUTH_RATE_LIMIT_WINDOW_SECONDS: int = 60
    DEFAULT_ORGANIZATION_SLUG: str = "default-org"
    DEFAULT_ORGANIZATION_NAME: str = "Default Organization"

    # Enterprise Integrations & Secure Connector Framework (Phase 10)
    CONNECTOR_ENCRYPTION_KEY: str = "dGVzdC1hdGxhcy1lbmNyeXB0aW9uLWtleS0zMmJ5dGVzISE="  # Base64 32-byte Fernet key
    CONNECTORS_MOCK_MODE: bool = True
    CONNECTOR_REQUEST_TIMEOUT_SECONDS: float = 15.0
    CONNECTOR_MAX_RETRIES: int = 2
    CONNECTOR_DEFAULT_PAGE_SIZE: int = 20
    CONNECTOR_MAX_PAGE_SIZE: int = 100
    CONNECTOR_MAX_PAGES_PER_REQUEST: int = 5
    OAUTH_STATE_EXPIRE_MINUTES: int = 10
    OAUTH_REDIRECT_BASE_URL: str = "http://localhost:8000/api/v1/connectors"

    # Organizational Intelligence & Analytics (Phase 11)
    ANALYTICS_DEFAULT_TIME_WINDOW: str = "last_30_days"
    ANALYTICS_MAX_RANGE_DAYS: int = 90
    ANALYTICS_CACHE_TTL_SECONDS: int = 60
    ANALYTICS_MAX_EXPORT_ROWS: int = 10000
    ANALYTICS_MIN_SAMPLES_FOR_PERCENTILES: int = 3
    ANALYTICS_ESTIMATED_CHARS_PER_TOKEN: int = 4

    # SaaS Control Plane, Plans, Quotas & Usage Governance (Phase 12)
    SAAS_DEFAULT_PLAN_CODE: str = "STARTER"
    SAAS_DEFAULT_TRIAL_DAYS: int = 14
    SAAS_DEFAULT_GRACE_DAYS: int = 7
    SAAS_MAX_USAGE_BATCH_SIZE: int = 1000
    SAAS_RESERVATION_TIMEOUT_SECONDS: int = 60
    SAAS_PLATFORM_ADMIN_ENABLED: bool = False

    # Production Infrastructure & DevOps Hardening (Phase 13)
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20
    DATABASE_POOL_TIMEOUT_SECONDS: int = 30
    DATABASE_POOL_RECYCLE_SECONDS: int = 1800
    DATABASE_POOL_PRE_PING: bool = True

    LOG_FORMAT: str = "json"  # json or text
    LOG_FILE_PATH: Optional[str] = None
    LOG_ROTATION_MAX_BYTES: int = 10 * 1024 * 1024  # 10 MB
    LOG_BACKUP_COUNT: int = 5

    BACKUP_DIR: str = "data/backups"
    BACKUP_RETENTION_DAYS: int = 30

    HTTP_CONNECT_TIMEOUT_SECONDS: float = 5.0
    HTTP_READ_TIMEOUT_SECONDS: float = 30.0
    STORAGE_WARNING_THRESHOLD_PERCENT: float = 85.0

    # Security, Privacy, Compliance Readiness & Disaster Recovery (Phase 14)
    ENCRYPTION_KEY_VERSION: str = "v1"
    ENCRYPTION_SECONDARY_KEYS: Optional[str] = None  # JSON string or comma-separated "v0:key0,v1:key1"
    PRIVACY_DEFAULT_CONVERSATION_RETENTION_DAYS: int = 365
    PRIVACY_DEFAULT_MEMORY_RETENTION_DAYS: int = 730
    PRIVACY_DEFAULT_AUDIT_RETENTION_DAYS: int = 1095
    SECURITY_POSTURE_CACHE_TTL_SECONDS: int = 60
    MAX_EXPORT_ARCHIVE_SIZE_BYTES: int = 50 * 1024 * 1024  # 50 MB


settings = Settings()



