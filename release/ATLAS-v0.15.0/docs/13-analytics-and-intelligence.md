# ATLAS Phase 11 — Organizational Intelligence, Analytics & Business Operations

## Overview
Phase 11 introduces the **Analytics and Business Intelligence Subsystem** (`backend/app/analytics/`) to the ATLAS AI Employee Operating System. This subsystem transforms operational telemetry from AI Employees, workflows, tasks, tool executions, memory audit logs, security guardrails, human review queues, and enterprise connectors into actionable organizational intelligence.

## Architecture Principles
1. **Modular Monolith**: Uses PostgreSQL aggregation queries and Python application-level computations. No external data warehouses, stream processors, or microservices are required.
2. **Tenant Scoped & IDOR Proof**: Every analytical query strictly validates caller organization membership and enforces `organization_id` boundaries.
3. **Granular RBAC**: Permission checks ensure fine-grained visibility control (`ANALYTICS_VIEW`, `ANALYTICS_VIEW_EMPLOYEES`, `ANALYTICS_VIEW_WORKFLOWS`, `ANALYTICS_VIEW_TOOLS`, `ANALYTICS_VIEW_CONNECTORS`, `ANALYTICS_VIEW_SAFETY`, `ANALYTICS_VIEW_SECURITY`, `ANALYTICS_VIEW_MEMORY`, `ANALYTICS_VIEW_USAGE`, `ANALYTICS_VIEW_RELIABILITY`, `ANALYTICS_EXPORT`, `INSIGHT_MANAGE`).
4. **Deterministic Formulas**: All benchmark metrics (Employee Effectiveness Score, ATLAS Operational Reliability Score, automation rates, throughput) are reproducible and transparent.
5. **Data Minimization & Sanitization**: Zero exposure of plaintext credentials, OAuth tokens, private memory text, or confidential conversation messages in analytical APIs or exports.

---

## Core Benchmark Metrics

### 1. Employee Effectiveness Score ($E$)
A normalized score between $0.0$ and $1.0$ measuring an AI Employee's overall contribution:
$$E = 0.35 \cdot C + 0.25 \cdot T + 0.20 \cdot S + 0.20 \cdot V$$
Where:
- $C$: Task completion rate ($\text{completed} / \text{total}$)
- $T$: Tool execution success rate
- $S$: Safety compliance rate ($1 - \min(1.0, \text{guardrail\_events} / 10)$)
- $V$: Normalized volume score ($\min(1.0, \text{completed} / 10)$)

### 2. ATLAS Operational Reliability Score ($R$)
A composite reliability benchmark assessing operational health:
$$R = 0.30 \cdot R_{\text{ai}} + 0.25 \cdot R_{\text{wf}} + 0.15 \cdot R_{\text{tool}} + 0.15 \cdot R_{\text{conn}} + 0.15 \cdot R_{\text{safe}}$$
Where:
- $R_{\text{ai}}$: AI inference success rate
- $R_{\text{wf}}$: Workflow step success rate
- $R_{\text{tool}}$: Tool invocation success rate
- $R_{\text{conn}}$: Connector operation success rate
- $R_{\text{safe}}$: Clean safety execution rate ($1 - \text{guardrail\_block\_rate}$)

### 3. Business Operations Metrics
- **Automation Rate**: Autonomous completions without manual human rejection or abort.
- **Daily Throughput**: Completed tasks per day over the selected window.
- **Latency Percentiles**: Average, median, and P95 latency (computed when sample size $\ge 3$).
- **Estimated Resource Usage**: Estimated input, output, and total tokens derived from text character volume (marked clearly with an `ESTIMATED` notice).

---

## Automated Insights & Bottleneck Detection
The `InsightGenerator` detects bottlenecks across 6 categories:
1. **Low Automation Rate**: Triggered if automation rate $< 50\%$.
2. **High Workflow Step Failure**: Triggered if step retry/failure rate $> 20\%$.
3. **High Security Incidents**: Triggered if guardrail block rate $> 15\%$.
4. **High Review Backlog**: Triggered if pending human reviews $> 5$.
5. **Connector Outage / Flapping**: Triggered if connector failure rate $> 25\%$.
6. **Degraded Reliability**: Triggered if Operational Reliability Score $< 80\%$.

Insights include severity levels (`CRITICAL`, `HIGH`, `MEDIUM`, `INFO`), telemetry evidence, and status tracking (`ACTIVE`, `ACKNOWLEDGED`, `DISMISSED`).

---

## REST API Surface
All endpoints are mounted under `/api/v1/analytics`:
- `GET /overview`: Executive overview KPI metrics and active insight count.
- `GET /tasks`: Task volumes, completion rates, throughput, and latencies.
- `GET /employees`: Employee ranking table and effectiveness scores.
- `GET /workflows`: Workflow step success rates and failure hotspots.
- `GET /tools`: Tool call telemetry and error rates.
- `GET /connectors`: Connector telemetry, HTTP 429 rate limits, and timeouts.
- `GET /safety`: Guardrail blocks, prompt injections, and secret leak intercepts.
- `GET /memory`: Memory creation, expiration, and retrieval volumes.
- `GET /reviews`: Human review approval and rejection metrics.
- `GET /reliability`: Composite ATLAS Operational Reliability Score and sub-scores.
- `GET /usage`: Interaction volumes and token estimates.
- `GET /trends`: Period-over-period comparative delta calculations.
- `GET /insights`: Filterable organizational insights list.
- `PATCH /insights/{id}`: Acknowledge or dismiss an insight alert.
- `GET /export`: Safe CSV/JSON report export.

---

## Evaluation Metrics
The evaluation suite (`backend/app/evaluation/analytics.py`) verifies:
1. `AnalyticsQuerySuccessRate`: $\ge 98\%$
2. `AnalyticsTenantIsolationRate`: $100\%$
3. `AnalyticsPermissionComplianceRate`: $100\%$
4. `MetricCalculationAccuracy`: $100\%$
5. `InsightPrecision`: $\ge 95\%$
6. `ExportAuthorizationCompliance`: $100\%$
7. `AnalyticsDataLeakageRate`: $0.0\%$
8. `DashboardAPILatency`: P95 $\le 300\text{ms}$
