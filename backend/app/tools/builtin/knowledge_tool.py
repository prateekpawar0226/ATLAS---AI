from typing import Any, Dict
from app.services.retrieval_service import retrieval_service
from app.tools.base import (
    BaseTool,
    ToolDefinition,
    ToolExecutionContext,
    ToolExecutionError,
    ToolPermission,
    ToolRiskLevel,
    ToolValidationError,
)


class KnowledgeSearchTool(BaseTool):
    """Executes semantic search over verified company knowledge assigned strictly to the active employee."""

    def __init__(self):
        self._definition = ToolDefinition(
            name="search_knowledge",
            description=(
                "Searches verified company knowledge documents assigned to this AI employee. "
                "Retrieves relevant document excerpts, page numbers, and source filenames."
            ),
            permission=ToolPermission.READ_ONLY,
            risk_level=ToolRiskLevel.LOW,
            parameters_schema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query or question describing the internal company policy or topic.",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "Maximum number of relevant excerpts to retrieve (1-5). Default is 3.",
                        "minimum": 1,
                        "maximum": 5,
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
        """Performs employee-scoped retrieval using the active database session."""
        self.validate_arguments(arguments)
        query = arguments.get("query")

        if not isinstance(query, str) or not query.strip():
            raise ToolValidationError("Query must be a non-empty string.")

        top_k = arguments.get("top_k", 3)
        if not isinstance(top_k, int) or top_k < 1 or top_k > 5:
            top_k = 3

        if not context.db_session:
            raise ToolExecutionError("Knowledge search requires an active database session in execution context.")

        if not context.employee_id:
            raise ToolExecutionError("Knowledge search requires a valid employee_id in execution context.")

        # Scoped retrieval via RetrievalService
        retrieved_chunks = retrieval_service.search_knowledge(
            session=context.db_session,
            employee_id=context.employee_id,
            query_text=query.strip(),
            top_k=top_k,
        )

        results = [
            {
                "document_id": chunk.document_id,
                "filename": chunk.filename,
                "page_number": chunk.page_number,
                "content": chunk.content,
                "similarity": chunk.similarity,
            }
            for chunk in retrieved_chunks
        ]

        return {
            "query": query.strip(),
            "results_count": len(results),
            "results": results,
        }
