# ATLAS — Product Requirements
Version: 0.1

## Users
Primary user: a business operator or administrator managing AI employees.

## V0.1 features
### Employee management
- Create employee
- Edit employee
- View employee
- Delete/archive employee
- Define name, role, responsibilities, instructions, and allowed tools

### Conversation
- Start conversation
- Send message
- Receive AI response
- Preserve conversation history

### Knowledge
- Add approved text/document knowledge
- Associate knowledge with an employee
- Retrieve relevant knowledge during conversations
- Show evidence/source references when available

### Safety
- Tool permissions are explicit
- No irreversible action without approval
- Reject access outside employee scope

### Observability
- Record request, response metadata, errors, latency, and token/cost metadata when provider exposes it

## V0.1 acceptance criteria
A new employee can be created and used in a conversation from the UI. The employee can answer using its configured role and approved knowledge. Unauthorized tools are unavailable. Errors are visible and logged.
