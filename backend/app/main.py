from app.db.session import engine, Base
from contextlib import asynccontextmanager
from pathlib import Path
import time
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.core.config_validator import validate_and_enforce_configuration
from app.core.logging import logger
from app.core.errors import register_exception_handlers
from app.middleware.correlation import CorrelationIdMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.observability.metrics import metrics_collector
from app.api.v1.router import api_router
from app.api.v1.endpoints.health import router as health_router
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.organizations import router as organizations_router
from app.api.v1.endpoints.employees import router as employees_router
from app.api.v1.endpoints.conversations import router as conversations_router
from app.api.v1.endpoints.knowledge import router as knowledge_router
from app.api.v1.endpoints.tools import router as tools_router
from app.api.v1.endpoints.evaluation import router as evaluation_router
from app.api.v1.endpoints.observability import router as observability_router
from app.api.v1.endpoints.memories import router as memories_router
from app.api.v1.endpoints.tasks import router as tasks_router
from app.api.v1.endpoints.guardrails import router as guardrails_router
from app.api.v1.endpoints.reviews import router as reviews_router
from app.api.v1.endpoints.connectors import router as connectors_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle hooks."""
    # 1. Validate environment configuration
    validate_and_enforce_configuration(settings)
    logger.info("Initializing %s v%s in %s mode", settings.PROJECT_NAME, settings.VERSION, settings.ENVIRONMENT)

    # 2. Ensure database schema and default owner user are initialized on startup
    if engine is not None:
        try:
            import app.models  # noqa: F401
            Base.metadata.create_all(bind=engine)
            
            # Safe column migration for SQLite if columns don't exist yet
            from sqlalchemy import text
            with engine.connect() as conn:
                for col_sql in [
                    "ALTER TABLE users ADD COLUMN failed_pin_attempts INTEGER DEFAULT 0",
                    "ALTER TABLE users ADD COLUMN locked_until DATETIME",
                ]:
                    try:
                        conn.execute(text(col_sql))
                        conn.commit()
                    except Exception:
                        pass
            
            logger.info("Database schema initialized / verified.")

            # Ensure default owner user exists on fresh database instances
            from app.db.session import SessionLocal
            from app.models.user import User
            from app.models.organization import Organization
            from app.models.membership import Membership
            from app.auth.password import password_hasher

            with SessionLocal() as db:
                owner_user = db.query(User).filter(User.email.in_(["prateek@atlas.com", "prateek@atlas(owner).com"])).first()
                if not owner_user:
                    default_org = db.query(Organization).filter(Organization.slug == "default-org").first()
                    if not default_org:
                        default_org = Organization(
                            name="Acme Global Dynamics",
                            slug="default-org",
                            status="ACTIVE",
                        )
                        db.add(default_org)
                        db.flush()

                    owner_user = User(
                        email="prateek@atlas.com",
                        password_hash=password_hasher.hash_password("Prateek@atlas0226"),
                        display_name="Prateek (Owner)",
                        status="ACTIVE",
                    )
                    db.add(owner_user)
                    db.flush()

                    membership = Membership(
                        organization_id=default_org.id,
                        user_id=owner_user.id,
                        role="OWNER",
                        status="ACTIVE",
                    )
                    db.add(membership)
                    db.commit()
                    logger.info("Owner account seeded: prateek@atlas(owner).com")
        except Exception as exc:
            logger.warning("Database schema or default owner initialization notice: %s", exc)

    yield

    # Graceful shutdown: log cleanup
    logger.info("Shutting down %s gracefully", settings.PROJECT_NAME)


def create_application() -> FastAPI:
    """FastAPI Application Factory."""
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # 1. Request metrics tracking middleware
    @app.middleware("http")
    async def metrics_middleware(request: Request, call_next):
        start_time = time.perf_counter()
        response = await call_next(request)
        duration_ms = round((time.perf_counter() - start_time) * 1000, 2)
        metrics_collector.record_http_request(response.status_code, duration_ms)
        return response

    # 2. Security Headers & Correlation Middleware
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(CorrelationIdMiddleware)

    # 3. Configure CORS Middleware
    if settings.CORS_ORIGINS:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=[str(origin) for origin in settings.CORS_ORIGINS],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    # 4. Standardized exception handlers
    register_exception_handlers(app)

    # 5. Direct root-level convenience endpoints
    app.include_router(health_router, tags=["Health"])
    app.include_router(auth_router, tags=["Auth"])
    app.include_router(users_router, tags=["Users"])
    app.include_router(organizations_router, tags=["Organizations"])
    app.include_router(employees_router, prefix="/employees", tags=["Employees"])
    app.include_router(conversations_router, prefix="/conversations", tags=["Conversations"])
    app.include_router(knowledge_router, tags=["Knowledge"])
    app.include_router(tools_router, prefix="/tools", tags=["Tools"])
    app.include_router(evaluation_router, tags=["Evaluations"])
    app.include_router(observability_router, tags=["Observability"])
    app.include_router(memories_router, tags=["Memories"])
    app.include_router(tasks_router, tags=["Tasks"])
    app.include_router(guardrails_router, tags=["Guardrails"])
    app.include_router(reviews_router, tags=["Reviews"])
    app.include_router(connectors_router, tags=["Connectors"])

    # 6. API v1 versioned router prefix
    app.include_router(api_router, prefix=settings.API_V1_STR)

    # 7. Single-Container Unified Mode: Serve frontend static SPA if present
    possible_static_paths = [
        Path("/app/static"),
        Path(__file__).resolve().parent.parent / "static",
        Path(__file__).resolve().parent.parent.parent / "frontend" / "dist",
    ]
    static_dir = next((p for p in possible_static_paths if p.is_dir() and (p / "index.html").exists()), None)

    if static_dir:
        from fastapi.staticfiles import StaticFiles
        from fastapi.responses import FileResponse

        assets_dir = static_dir / "assets"
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="static_assets")

        @app.get("/", tags=["Frontend"])
        @app.get("/{full_path:path}", tags=["Frontend"], include_in_schema=False)
        async def serve_spa(full_path: str = ""):
            # Do not intercept API, docs, redoc, openapi, or health endpoints
            if full_path and (
                full_path.startswith("api")
                or full_path.startswith("docs")
                or full_path.startswith("redoc")
                or full_path.startswith("health")
                or full_path.startswith("openapi.json")
            ):
                return {"detail": "Endpoint not found"}

            if full_path:
                candidate = static_dir / full_path
                if candidate.is_file():
                    return FileResponse(str(candidate))

            return FileResponse(str(static_dir / "index.html"))
    else:
        @app.get("/", tags=["Root"])
        def root():
            return {
                "name": settings.PROJECT_NAME,
                "version": settings.VERSION,
                "environment": settings.ENVIRONMENT,
                "docs": "/docs",
                "health": "/health",
            }

    return app


app = create_application()
