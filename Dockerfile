# ==============================================================================
# ATLAS AI Employee Operating System — Unified Production Dockerfile
# Multi-Stage Build: Hardened, Non-Root, Full-Stack Container (FastAPI + React SPA)
# ==============================================================================

# ------------------------------------------------------------------------------
# Stage 1: Build Frontend Assets (Vite / React)
# ------------------------------------------------------------------------------
FROM node:20-alpine AS frontend-builder
WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci || npm install

COPY frontend/ ./
RUN npm run build

# ------------------------------------------------------------------------------
# Stage 2: Build Python Dependencies
# ------------------------------------------------------------------------------
FROM python:3.13-slim AS backend-builder
WORKDIR /build

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# ------------------------------------------------------------------------------
# Stage 3: Final Hardened Full-Stack Runtime
# ------------------------------------------------------------------------------
FROM python:3.13-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PATH=/home/appuser/.local/bin:$PATH \
    PORT=8000 \
    DATABASE_URL=sqlite:///./data/atlas_prod.db \
    ALLOW_SQLITE_IN_PROD=true

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Create secure non-root system user
RUN useradd -m -u 1000 -s /bin/bash appuser

# Copy installed python dependencies from builder
COPY --from=backend-builder --chown=appuser:appuser /root/.local /home/appuser/.local

# Copy backend application source
COPY --chown=appuser:appuser backend/ /app/

# Copy built frontend SPA assets into static directory
COPY --from=frontend-builder --chown=appuser:appuser /app/frontend/dist /app/static

# Create writable storage and backup directories with strict permissions
RUN mkdir -p /app/data/uploads /app/data/backups && \
    chown -R appuser:appuser /app

# Switch to non-privileged user
USER appuser

EXPOSE 8000

# Container liveness healthcheck (dynamically adapts to $PORT)
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:${PORT:-8000}/health/live || exit 1

# Start Uvicorn ASGI server honoring the dynamically assigned PORT (e.g. on Render/Cloud)
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
