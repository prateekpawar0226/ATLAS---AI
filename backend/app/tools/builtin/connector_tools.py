"""Connector-backed tools enabling AI Employees to query external business systems."""

from typing import Any, Dict
from app.connectors.permissions import ConnectorCapability
from app.connectors.service import connector_service
from app.tools.base import (
    BaseTool,
    ToolDefinition,
    ToolExecutionContext,
    ToolExecutionError,
    ToolPermission,
    ToolRiskLevel,
    ToolValidationError,
)


class SearchExternalFilesTool(BaseTool):
    """Tool allowing AI Employees to search authorized external cloud storage files (Google Drive / OneDrive)."""

    def __init__(self):
        self._definition = ToolDefinition(
            name="search_external_files",
            description=(
                "Searches authorized external cloud drives (e.g. Google Drive, OneDrive) "
                "for company documents matching the query."
            ),
            permission=ToolPermission.READ_ONLY,
            risk_level=ToolRiskLevel.LOW,
            parameters_schema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Keywords or title of the document to find.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of files to return (1-20). Default is 5.",
                        "minimum": 1,
                        "maximum": 20,
                    },
                },
                "required": ["query"],
                "additionalProperties": False,
            },
            enabled=True,
        )

    @property
    def definition(self) -> ToolDefinition:
        return self._definition

    def execute(self, arguments: Dict[str, Any], context: ToolExecutionContext) -> Dict[str, Any]:
        self.validate_arguments(arguments)
        query = arguments.get("query", "").strip()

        if not context.db_session or not context.employee_id:
            raise ToolExecutionError("Tool execution requires active db session and employee context.")

        org_id = context.organization_id if hasattr(context, "organization_id") and context.organization_id else "default-org"

        # Attempt Google Drive capability first, fallback to Graph if assigned
        res = connector_service.execute_capability(
            db=context.db_session,
            organization_id=org_id,
            employee_id=context.employee_id,
            capability=ConnectorCapability.GOOGLE_DRIVE_FILES_SEARCH.value,
            params={"query": query, "limit": arguments.get("limit", 5)},
        )

        items = res.items if hasattr(res, "items") else res
        return {
            "query": query,
            "count": len(items),
            "files": [
                {
                    "id": getattr(f, "external_id", getattr(f, "id", "")),
                    "name": getattr(f, "name", ""),
                    "mime_type": getattr(f, "mime_type", ""),
                    "snippet": getattr(f, "content_snippet", ""),
                    "web_url": getattr(f, "web_url", ""),
                }
                for f in items
            ],
        }


class GetExternalFileTool(BaseTool):
    """Tool allowing AI Employees to retrieve a specific file from external storage."""

    def __init__(self):
        self._definition = ToolDefinition(
            name="get_external_file",
            description="Retrieves details and content snippet of a specific external document by ID.",
            permission=ToolPermission.READ_ONLY,
            risk_level=ToolRiskLevel.LOW,
            parameters_schema={
                "type": "object",
                "properties": {
                    "file_id": {
                        "type": "string",
                        "description": "Unique identifier of the external file.",
                    },
                },
                "required": ["file_id"],
                "additionalProperties": False,
            },
            enabled=True,
        )

    @property
    def definition(self) -> ToolDefinition:
        return self._definition

    def execute(self, arguments: Dict[str, Any], context: ToolExecutionContext) -> Dict[str, Any]:
        self.validate_arguments(arguments)
        file_id = arguments.get("file_id", "").strip()

        if not context.db_session or not context.employee_id:
            raise ToolExecutionError("Tool execution requires active db session and employee context.")

        org_id = context.organization_id if hasattr(context, "organization_id") and context.organization_id else "default-org"

        doc = connector_service.execute_capability(
            db=context.db_session,
            organization_id=org_id,
            employee_id=context.employee_id,
            capability=ConnectorCapability.GOOGLE_DRIVE_FILES_GET.value,
            params={"file_id": file_id},
        )
        if not doc:
            return {"found": False, "file_id": file_id}

        return {
            "found": True,
            "id": getattr(doc, "external_id", getattr(doc, "id", "")),
            "name": getattr(doc, "name", ""),
            "mime_type": getattr(doc, "mime_type", ""),
            "snippet": getattr(doc, "content_snippet", ""),
            "web_url": getattr(doc, "web_url", ""),
        }


class SearchExternalMessagesTool(BaseTool):
    """Tool allowing AI Employees to search team chat communications (Slack / Teams)."""

    def __init__(self):
        self._definition = ToolDefinition(
            name="search_external_messages",
            description="Searches authorized workplace collaboration channels (e.g. Slack) for messages matching keywords.",
            permission=ToolPermission.READ_ONLY,
            risk_level=ToolRiskLevel.LOW,
            parameters_schema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Keywords to search in team communications.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of messages to return (1-20). Default is 5.",
                        "minimum": 1,
                        "maximum": 20,
                    },
                },
                "required": ["query"],
                "additionalProperties": False,
            },
            enabled=True,
        )

    @property
    def definition(self) -> ToolDefinition:
        return self._definition

    def execute(self, arguments: Dict[str, Any], context: ToolExecutionContext) -> Dict[str, Any]:
        self.validate_arguments(arguments)
        query = arguments.get("query", "").strip()

        if not context.db_session or not context.employee_id:
            raise ToolExecutionError("Tool execution requires active db session and employee context.")

        org_id = context.organization_id if hasattr(context, "organization_id") and context.organization_id else "default-org"

        res = connector_service.execute_capability(
            db=context.db_session,
            organization_id=org_id,
            employee_id=context.employee_id,
            capability=ConnectorCapability.SLACK_MESSAGES_SEARCH.value,
            params={"query": query, "limit": arguments.get("limit", 5)},
        )

        items = res.items if hasattr(res, "items") else res
        return {
            "query": query,
            "count": len(items),
            "messages": [
                {
                    "id": getattr(m, "external_id", getattr(m, "id", "")),
                    "channel": getattr(m, "channel_name", ""),
                    "sender": getattr(m, "sender_name", ""),
                    "content": getattr(m, "content", ""),
                    "timestamp": str(getattr(m, "timestamp", "")),
                }
                for m in items
            ],
        }


class ListCalendarEventsTool(BaseTool):
    """Tool allowing AI Employees to view upcoming calendar schedule events."""

    def __init__(self):
        self._definition = ToolDefinition(
            name="list_calendar_events",
            description="Lists upcoming calendar schedule events and meetings.",
            permission=ToolPermission.READ_ONLY,
            risk_level=ToolRiskLevel.LOW,
            parameters_schema={
                "type": "object",
                "properties": {
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of events to return (1-20). Default is 5.",
                        "minimum": 1,
                        "maximum": 20,
                    },
                },
                "additionalProperties": False,
            },
            enabled=True,
        )

    @property
    def definition(self) -> ToolDefinition:
        return self._definition

    def execute(self, arguments: Dict[str, Any], context: ToolExecutionContext) -> Dict[str, Any]:
        self.validate_arguments(arguments)

        if not context.db_session or not context.employee_id:
            raise ToolExecutionError("Tool execution requires active db session and employee context.")

        org_id = context.organization_id if hasattr(context, "organization_id") and context.organization_id else "default-org"

        res = connector_service.execute_capability(
            db=context.db_session,
            organization_id=org_id,
            employee_id=context.employee_id,
            capability=ConnectorCapability.CALENDAR_EVENTS_LIST.value,
            params={"limit": arguments.get("limit", 5)},
        )

        items = res.items if hasattr(res, "items") else res
        return {
            "count": len(items),
            "events": [
                {
                    "id": getattr(e, "external_id", getattr(e, "id", "")),
                    "title": getattr(e, "title", ""),
                    "description": getattr(e, "description", ""),
                    "start_time": str(getattr(e, "start_time", "")),
                    "end_time": str(getattr(e, "end_time", "")),
                    "location": getattr(e, "location", ""),
                    "attendees": getattr(e, "attendees", []),
                }
                for e in items
            ],
        }
