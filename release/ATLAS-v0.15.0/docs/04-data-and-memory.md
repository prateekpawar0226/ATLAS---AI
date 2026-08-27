# ATLAS — Data and Memory
Version: 0.6.0 (Phase 6 Implementation)

## Storage
Primary database: PostgreSQL 16 managed via SQLAlchemy 2.0 and Alembic migrations.

## System Entities
- `employees`: AI Employee persona, configuration, and instructions.
- `conversations`: Conversation sessions scoped to AI Employees.
- `messages`: Chronological user and assistant message records.
- `documents`: Uploaded knowledge files (PDF, TXT, Markdown).
- `document_chunks`: Extracted text chunks with 1536-dim vector embeddings.
- `tool_executions`: Auditable records of sandboxed tool executions.
- `evaluation_cases`: Benchmark test cases for AI quality evaluation.
- `evaluation_runs`: Test run executions and aggregated metrics.
- `evaluation_case_results`: Individual test case outcomes and assertion metrics.
- `ai_interactions`: End-to-end request tracing with stage timings.
- `memories`: Learned user preferences, task context, and explicit memories.
- `memory_audit_logs`: Audit trail for memory creation, access, updates, archival, and deletion.

## Architectural Distinction: Knowledge vs Memory vs History

```text
+-----------------------------------------------------------------------------------+
| 1. COMPANY KNOWLEDGE (RAG Layer - Phase 3)                                        |
|    - Authoritative, uploaded organizational policies, manuals, and documents.    |
|    - Isolated per employee; retrieved via semantic vector similarity.              |
+-----------------------------------------------------------------------------------+
| 2. LEARNED EMPLOYEE MEMORY (Context Layer - Phase 6)                              |
|    - Cross-session preferences, active project context, and explicit instructions.|
|    - Categorized as USER_PREFERENCE, TASK_CONTEXT, or EXPLICIT_MEMORY.             |
|    - Scoped to employee + user; deduplicated; secret-filtered; audited.          |
+-----------------------------------------------------------------------------------+
| 3. CONVERSATION HISTORY (Session Layer - Phase 2)                                 |
|    - Ephemeral turn-by-turn messages within an active conversation thread.        |
+-----------------------------------------------------------------------------------+
```

## Memory Lifecycle & Rules

### Memory Types
1. `USER_PREFERENCE`: Behavioral guidelines and formatting preferences (e.g. "User prefers concise bullet points").
2. `TASK_CONTEXT`: Current working context and project parameters (e.g. "Current project is preparing Q4 onboarding").
3. `EXPLICIT_MEMORY`: Explicitly requested operational rules (e.g. "Manager approval required for cloud changes").

### Memory States
- `ACTIVE`: Participates in retrieval and conversation prompt assembly.
- `ARCHIVED`: Retained for auditability but excluded from active retrieval.
- `DELETED`: Soft-deleted via `deleted_at`, permanently excluded from retrieval.

### Memory Extraction & Confidence
- **RuleBasedMemoryExtractor**: Detects explicit commands ("Remember that...", "Please note...", "I prefer...").
- **Confidence Calibration**:
  - High ($\ge 0.80$): Automatic storage permitted.
  - Medium ($0.50 - 0.79$): Candidate requiring confirmation.
  - Low ($< 0.50$): Rejected.
- **Normal Conversational Content**: Not automatically converted to memory.

### Deduplication & Consolidation
- Exact and normalized comparisons merge duplicate statements and update timestamps/importance without creating redundant records.

### Ranking & Retrieval Formula
$$\text{Memory Score} = \text{Relevance} \times \text{Confidence} \times \text{Importance} \times \text{Recency Factor}$$
where $\text{Recency Factor} = \frac{1}{1 + \frac{\Delta t}{7 \text{ days}}}$.

### Security Controls
- **Secret Rejection**: Automatically detects and rejects API keys (`sk-...`), passwords, and bearer tokens before persistence.
- **Prompt Injection Defense**: Drops instructions attempting to override memory rules or store all conversation turns.
- **Strict Scope Isolation**: Enforces `employee_id` and `user_scope_id` boundaries.
