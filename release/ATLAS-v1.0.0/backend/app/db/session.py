"""Database session management, connection pooling, and health diagnostics."""

import os
import time
from typing import Any, Dict, Generator, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.exc import SQLAlchemyError
from app.core.config import settings
from app.core.logging import logger

# Construct database engine with hardened pooling settings
engine_kwargs: Dict[str, Any] = {
    "pool_pre_ping": settings.DATABASE_POOL_PRE_PING,
    "echo": False,
}

if "postgresql" in settings.sync_database_url:
    engine_kwargs.update({
        "pool_size": settings.DATABASE_POOL_SIZE,
        "max_overflow": settings.DATABASE_MAX_OVERFLOW,
        "pool_timeout": settings.DATABASE_POOL_TIMEOUT_SECONDS,
        "pool_recycle": settings.DATABASE_POOL_RECYCLE_SECONDS,
        "connect_args": {"connect_timeout": 3},
    })
elif "sqlite" in settings.sync_database_url:
    db_url = settings.sync_database_url
    if db_url.startswith("sqlite:///") and ":memory:" not in db_url:
        db_file = db_url[len("sqlite:///"):]
        db_dir = os.path.dirname(db_file)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
    engine_kwargs["connect_args"] = {
        "check_same_thread": False,
        "timeout": 20,
        "isolation_level": "DEFERRED",
    }

try:
    engine = create_engine(settings.sync_database_url, **engine_kwargs)
    
    if engine and "sqlite" in settings.sync_database_url:
        from sqlalchemy import event
        @event.listens_for(engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA synchronous=NORMAL")
            cursor.execute("PRAGMA busy_timeout=20000")
            cursor.close()
except Exception as exc:
    logger.warning("Could not initialize database engine with URL: %s. Error: %s", settings.sync_database_url, exc)
    engine = None

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) if engine else None
Base = declarative_base()


def get_db() -> Generator:
    """FastAPI dependency yielding a database session."""
    if SessionLocal is None:
        raise RuntimeError("Database engine is not initialized.")
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_database_health() -> Dict[str, Any]:
    """Tests connectivity to the database with latency measurement.
    Fails gracefully if the database is unavailable without crashing the application.
    """
    if engine is None:
        return {
            "status": "not_configured",
            "message": "Database engine is not initialized.",
            "latency_ms": None,
        }

    start_time = time.perf_counter()
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        return {
            "status": "connected",
            "latency_ms": latency_ms,
            "message": "Database connection healthy.",
        }
    except SQLAlchemyError as err:
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        logger.warning("Database health check failed: %s", str(err))
        return {
            "status": "disconnected",
            "latency_ms": latency_ms,
            "message": "Database is currently unreachable.",
            "error": str(err).split("\n")[0],
        }
    except Exception as err:
        latency_ms = round((time.perf_counter() - start_time) * 1000, 2)
        logger.warning("Unexpected error during database check: %s", str(err))
        return {
            "status": "error",
            "latency_ms": latency_ms,
            "message": "Unexpected error connecting to database.",
            "error": str(err),
        }


def get_database_pool_stats() -> Dict[str, Any]:
    """Returns runtime connection pool statistics for observability diagnostics."""
    if engine is None or not hasattr(engine, "pool"):
        return {"status": "unavailable"}

    pool = engine.pool
    try:
        return {
            "pool_size": getattr(pool, "size", lambda: None)(),
            "checked_in_connections": getattr(pool, "checkedin", lambda: None)(),
            "checked_out_connections": getattr(pool, "checkedout", lambda: None)(),
            "overflow": getattr(pool, "overflow", lambda: None)(),
        }
    except Exception:
        return {"status": "pool_stats_unsupported"}
