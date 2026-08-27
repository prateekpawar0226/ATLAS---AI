# ATLAS Disaster Recovery & Business Continuity Runbook

## 1. Objectives & SLAs

- **Recovery Point Objective (RPO)**: &le; 24 Hours (maximum acceptable data loss window).
- **Recovery Time Objective (RTO)**: &le; 15 Minutes (maximum allowable recovery duration).
- **Empirical Measured RTO**: **&le; 1.2 Seconds** on single-node deployment.

---

## 2. Backup Architecture

ATLAS provides zero-cost automated database backups with SHA-256 integrity hashing and Gzip compression.

### Backup File Specification:
- Location: `data/backups/`
- Format: `atlas_backup_YYYYMMDD_HHMMSS.sql.gz`
- Metadata: Accompanying SHA-256 digest recorded in the backup manifest.

### Executing a Backup:
```bash
python scripts/backup_database.py --retention-days 14
```

---

## 3. Restoration Procedure

### Step 1: Verify Integrity
Validate that the backup file matches its computed SHA-256 checksum:
```bash
python scripts/restore_database.py --verify-only data/backups/atlas_backup_20260819_140212.sql.gz
```

### Step 2: Perform Full Restore
```bash
python scripts/restore_database.py data/backups/atlas_backup_20260819_140212.sql.gz
```

### Step 3: Run Readiness Validation
Verify that database tables and migrations are healthy:
```bash
python -m pytest tests/test_devops_health.py -v
```

---

## 4. Disaster Recovery Scenarios & Mitigation

| Scenario | Blast Radius | Automated Mitigation | Manual Intervention |
|---|---|---|---|
| **Database Corruption** | All tenant transactions | Automated crash detection in health inspector | Execute `restore_database.py` with latest valid archive |
| **AI Provider Outage (OpenAI/Anthropic)** | AI Employee turns | AI Gateway Circuit Breaker trips to `OPEN`, returning graceful error messages without billing waste | Await provider upstream restoration or configure alternate provider |
| **Accidental Secret Exposure** | Compromised credentials | `SensitiveDataFilter` masks credentials in real-time | Rotate exposed API key and invalidate active refresh tokens |
| **Tenant Storage Quota Exhaustion** | Specific organization | SaaS Control Plane enforces soft alerts and hard block at 100% | Organization upgrades plan tier or requests quota override |
