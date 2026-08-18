# ATLAS — Tool System & Secure Connector Integration
Version: 0.10.0

## Tool Contract
Each tool declares:
- `name`: Unique identifier
- `description`: LLM-optimized reasoning explanation
- `parameters_schema`: JSON schema parameter contract
- `permission`: Required permission (`READ_ONLY`, `COMPUTATION`, `ACTION`)
- `risk_level`: Operational risk classification (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`)
- `enabled`: Dynamic availability switch

## Safe Builtin Tools
1. `search_knowledge`: Scoped RAG semantic search across approved employee documents (`READ_ONLY`, `LOW`).
2. `calculator`: AST-parsed mathematical computation sandbox (`COMPUTATION`, `LOW`).
3. `get_current_datetime`: Real-time system clock and timezone retrieval (`READ_ONLY`, `LOW`).

## Connector-Backed Tools (Phase 10)
4. `search_external_files`: Queries authorized Google Drive / OneDrive folders for matching documents (`READ_ONLY`, `LOW`).
5. `get_external_file`: Retrieves document metadata and content snippets by external ID (`READ_ONLY`, `LOW`).
6. `search_external_messages`: Searches workplace collaboration channels (Slack) for messages (`READ_ONLY`, `LOW`).
7. `list_calendar_events`: Retrieves upcoming calendar schedule events and attendee details (`READ_ONLY`, `LOW`).

## Connector Authorization & Guardrail Pipeline
1. **Input Scan**: `GuardrailEngine` detects and blocks prompt injection attempts before tool dispatch.
2. **Tool Safety Guard**: Validates tool registration, permission level, and parameter lengths.
3. **Connector Authorization Gate**: `ConnectorService` verifies active connection status, organization tenant boundaries, and employee-specific capability permissions (`EmployeeConnectorPermission`).
4. **Adapter Execution**: Symmetrically decrypted credentials are passed to the adapter with timeout bounds and retry limits.
5. **Untrusted Data Normalization**: External content is sanitized into standard domain models (`ExternalDocument`, `ExternalMessage`, `CalendarEvent`).
6. **Output Guardrail Scan**: Auto-redacts any accidental credentials or API keys present in external documents.
7. **Immutable Audit Trail**: Logs every connector action to `ConnectorAuditEvent` with credentials scrubbed.
