# ATLAS Security Incident Response Plan & Runbook

> [!IMPORTANT]
> **Operational Scope:** This runbook provides actionable procedures for detecting, triaging, containing, mitigating, and recovering from security events within an ATLAS deployment.

---

## 1. Incident Severity Classification Matrix

| Severity | Definition / Trigger Criteria | Target Triage Time | Target Containment Time | Escalation Path |
| :--- | :--- | :--- | :--- | :--- |
| **CRITICAL** | Confirmed data exfiltration, active cross-tenant isolation breach, compromised encryption master key, or remote code execution. | < 15 Minutes | < 1 Hour | Lead Security Engineer, Engineering VP, Legal Counsel |
| **HIGH** | Repeated prompt injection bypass resulting in tool abuse, unauthorized credential modification, broken RBAC bypass, or connector token leakage. | < 30 Minutes | < 4 Hours | Lead Security Engineer, Backend Team Lead |
| **MEDIUM** | Elevated error rates due to DDoS/rate-limit triggers, transient OAuth failure across multiple tenants, or unhandled input parsing errors. | < 2 Hours | < 24 Hours | On-call Backend Engineer |
| **LOW** | Malformed spreadsheet export format, minor UI telemetry desync, or benign suspicious login flagged by rate limiting. | < 1 Business Day | Next Sprint | Software Engineer |

---

## 2. Incident Handling Lifecycle

```mermaid
graph TD
    A[1. DETECTED] --> B[2. TRIAGED]
    B --> C[3. CONTAINED]
    C --> D[4. RECOVERED]
    D --> E[5. CLOSED & POST-MORTEM]
```

### Stage 1: Detection & Alerting
- **Sources**: Automated Prometheus alert rules (`AtlasRateLimitSpike`, `AtlasDatabaseDown`), `/api/v1/security/incidents` logging, structured log anomaly detection, or human operator reports.
- **Action**: Register incident via `POST /api/v1/security/incidents` or backend service call.

### Stage 2: Triage & Initial Assessment
- Verify if tenant data boundaries were breached.
- Identify affected components (`auth`, `connectors`, `guardrails`, `database`, `ai_gateway`).
- Determine severity level based on classification matrix.

### Stage 3: Containment Runbooks

#### Runbook A: Compromised User Credentials / Token Replay
1. **Immediate Revocation**: Call `DELETE /api/v1/security/sessions/{session_id}` or execute database revocation:
   ```sql
   UPDATE refresh_tokens SET revoked_at = NOW() WHERE user_id = '<compromised_user_id>';
   ```
2. **Account Suspension**:
   ```sql
   UPDATE users SET status = 'SUSPENDED' WHERE id = '<compromised_user_id>';
   ```
3. **Session Purge**: Invalidate active JWTs via secret key rotation if system-wide breach suspected.

#### Runbook B: Compromised Connector Secrets
1. **Revoke Upstream**: Invalidate OAuth application credentials in the external provider (Google Cloud Console, Slack API, Microsoft Entra ID).
2. **Rotate Local Encryption Keys**:
   - Set `ENCRYPTION_KEY_VERSION="v2"` in environment.
   - Run `KeyRotationService.re_encrypt()` on stored connector credentials.

#### Runbook C: Prompt Injection / Malicious Tool Abuse
1. **Pause Affected AI Employee**:
   ```sql
   UPDATE employees SET status = 'paused' WHERE id = '<employee_id>';
   ```
2. **Review Guardrail Logs**: Inspect `guardrail_events` table for matched adversarial tokens and update `input_guardrail.py` pattern regexes.

### Stage 4: Recovery & Restoration
- Verify integrity of database using `scripts/restore.py`.
- Ensure all affected services pass health probes (`/health/ready`, `/health/live`).
- Move incident state to `RECOVERED` in Security Center.

### Stage 5: Post-Mortem & Closure
- Conduct blameless root cause analysis (RCA) within 72 hours.
- Document mitigations in `security_reviews` table.
- Close incident record (`PATCH /api/v1/security/incidents/{id}` with `status="CLOSED"`).
