# ATLAS AI Employee OS — Production Deployment Guide & Runbook

This guide details the exact step-by-step procedure for deploying ATLAS v1.0.0 to production environments.

---

## 1. Pre-Deployment Preparation

### System Requirements:
- **OS**: Linux (Ubuntu 22.04 LTS / Debian 12 / RHEL 9) or Windows Server
- **CPU**: 2+ Cores (4+ Recommended)
- **RAM**: 4GB+ (8GB Recommended)
- **Disk**: 20GB+ SSD Storage
- **Runtime**: Docker Engine 24+ and Docker Compose v2+ OR Python 3.10+ & Node.js 18+

---

## 2. Standard 10-Step Release Deployment Sequence

```mermaid
graph TD
    A[1. Environment Preparation] --> B[2. Secrets Provisioning]
    B --> C[3. Pre-Migration Backup]
    C --> D[4. Database Migrations]
    D --> E[5. Image Build / Release Pull]
    E --> F[6. Container Startup]
    F --> G[7. Health & Readiness Verification]
    G --> H[8. Production Smoke Tests]
    H --> I[9. Telemetry & Metrics Confirmation]
    I --> J[10. Release Sign-Off]
```

### Step 1: Prepare Environment & Repository
```bash
git clone https://github.com/your-org/atlas.git /opt/atlas
cd /opt/atlas
git checkout v1.0.0
```

### Step 2: Configure Production Secrets
```bash
cp .env.production.example .env.production
chmod 600 .env.production
# Edit .env.production with secure production credentials (JWT secrets, PostgreSQL passwords, AI provider keys)
```

### Step 3: Database Backup (If Upgrading Existing Deployment)
```bash
python scripts/backup_database.py --retention-days 30
```

### Step 4: Run Database Migrations
```bash
docker compose -f docker-compose.prod.yml run --rm backend alembic upgrade head
```

### Step 5: Build & Pull Container Images
```bash
docker compose -f docker-compose.prod.yml build
```

### Step 6: Start Application Services
```bash
docker compose -f docker-compose.prod.yml up -d
```

### Step 7: Verify Readiness Probes
```bash
# Liveness Probe
curl -f http://localhost/health/live

# Deep Readiness Probe
curl -f http://localhost/health/ready
```

### Step 8: Execute Production Smoke Tests
```bash
docker compose -f docker-compose.prod.yml exec backend python -m pytest tests/test_devops_health.py -v
```

### Step 9: Confirm Metrics & Release Scorecard
```bash
curl -f http://localhost/api/v1/release/readiness
```
Ensure response contains: `"release_status": "RELEASED"` and `"is_released": true`.

### Step 10: Release Confirmation
DNS points to reverse proxy; HTTPS certificate renewal is verified.

---

## 3. Rollback Runbook

If a critical blocker occurs post-deployment:

1. **Stop Current Services**:
   ```bash
   docker compose -f docker-compose.prod.yml down
   ```
2. **Restore Database from Pre-Deployment Backup**:
   ```bash
   python scripts/restore_database.py data/backups/atlas_backup_PRE_DEPLOYMENT.sql.gz
   ```
3. **Checkout Previous Stable Tag**:
   ```bash
   git checkout v0.16.0
   ```
4. **Restart Previous Containers**:
   ```bash
   docker compose -f docker-compose.prod.yml up -d
   ```
5. **Verify Health**:
   ```bash
   curl -f http://localhost/health/ready
   ```
