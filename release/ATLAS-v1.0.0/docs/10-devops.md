# ATLAS — DevOps & Deployment Specification
Version: 0.13.0

## Local Development Setup
- **Backend**: FastAPI with Python 3.13 (`uvicorn app.main:app --reload --port 8000`)
- **Frontend**: Vite + React + TypeScript (`npm run dev`)
- **Database**: PostgreSQL 16+ (or SQLite in-memory for testing)
- **Migrations**: Alembic (`alembic upgrade head`)
- **Reverse Proxy**: Nginx Alpine (`docker/nginx/nginx.conf`)

## Environment Architecture
ATLAS enforces four standardized environment profiles:
- `DEVELOPMENT`: Hot reload, debug logging, local CORS.
- `TEST`: Isolated in-memory execution, mock judges.
- `STAGING`: Pre-production validation with hardened secrets.
- `PRODUCTION`: Non-root containers, strict validation, zero wildcard CORS, JSON logging, SHA-256 verified backups.

## Operational CLI Tools
- **Secret Scanner**: `python scripts/secret_scan.py`
- **Database Backup**: `python scripts/backup.py`
- **Database Restore**: `python scripts/restore.py <archive.sql.gz>`
- **System Maintenance**: `python scripts/maintenance.py`
- **Performance Benchmark**: `python scripts/load_test.py`
- **Deployment Smoke Test**: `python scripts/smoke_test.py`

## Continuous Integration (CI) Pipeline (`.github/workflows/ci.yml`)
1. Security & secret leakage scanning (`python scripts/secret_scan.py`).
2. Python dependencies installation and full pytest suite (`python -m pytest ../tests/ -v`).
3. Frontend typecheck and production bundle build (`npm run build`).
4. Container build verification for backend and frontend Dockerfiles.
5. All 406 automated tests verified with 100% green rate.

For full operations reference, see [docs/15-production-operations.md](file:///c:/Users/SAKSHI/Desktop/ATLAS_v0_1_Documentation/docs/15-production-operations.md).

