# ATLAS — Architecture
Version: 0.1

## Architecture style
Start as a modular monolith.

```text
Web UI
  |
API / Application Layer
  |
+-----------------------------+
| Employee Service            |
| Conversation Service        |
| Knowledge Service           |
| AI Gateway                  |
| Tool/Permission Service     |
| Audit/Logging Service       |
+-----------------------------+
  |
PostgreSQL + Vector/Embedding Store
  |
External AI Provider
```

## Why modular monolith
It is easier for a student to develop, test, debug, deploy, and understand. Modules have clear boundaries so they can later be extracted into services if required.

## Core request flow
1. Authenticate user.
2. Load employee configuration.
3. Validate permissions.
4. Retrieve relevant knowledge.
5. Build model context.
6. Call AI gateway.
7. Validate output.
8. Persist conversation and audit metadata.
9. Return response.

## Architectural rules
- Business logic must not be embedded directly in UI components.
- AI providers must be accessed through an AI Gateway interface.
- Tools must declare permissions.
- Secrets must come from environment/configuration, never source code.
