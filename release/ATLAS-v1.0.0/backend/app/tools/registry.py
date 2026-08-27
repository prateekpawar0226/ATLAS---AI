from typing import Dict, List, Optional
from app.core.logging import logger
from app.tools.base import BaseTool, ToolDefinition, ToolError
from app.tools.builtin.calculator import CalculatorTool
from app.tools.builtin.datetime_tool import DateTimeTool
from app.tools.builtin.knowledge_tool import KnowledgeSearchTool
from app.tools.builtin.connector_tools import (
    SearchExternalFilesTool,
    GetExternalFileTool,
    SearchExternalMessagesTool,
    ListCalendarEventsTool,
)
from app.tools.builtin.public_apis_tool import PublicAPIsTool


class ToolRegistryError(ToolError):
    """Raised on registry conflicts or invalid operations."""
    pass


class ToolRegistry:
    """Central registry managing tool instances, metadata schemas, and validation."""

    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}

    def register_tool(self, tool: BaseTool) -> None:
        """Registers a tool into the system. Rejects duplicate registrations."""
        name = tool.definition.name
        if name in self._tools:
            raise ToolRegistryError(f"Tool with name '{name}' is already registered.")
        self._tools[name] = tool
        logger.info("Registered tool '%s' (permission=%s)", name, tool.definition.permission.value)

    def get_tool(self, name: str) -> Optional[BaseTool]:
        """Retrieves a registered tool by its unique name."""
        return self._tools.get(name)

    def list_tools(self, enabled_only: bool = True) -> List[BaseTool]:
        """Returns all registered tool instances."""
        if enabled_only:
            return [tool for tool in self._tools.values() if tool.definition.enabled]
        return list(self._tools.values())

    def list_definitions(self, enabled_only: bool = True) -> List[ToolDefinition]:
        """Returns metadata definitions for registered tools."""
        return [tool.definition for tool in self.list_tools(enabled_only=enabled_only)]

    def get_openai_tool_definitions(self) -> List[Dict]:
        """Exports all enabled tools as OpenAI-compatible tool specifications."""
        return [tool.definition.to_openai_format() for tool in self.list_tools(enabled_only=True)]

    def clear(self) -> None:
        """Clears all registered tools (used during testing)."""
        self._tools.clear()


# Default singleton registry populated with standard tools
def create_default_tool_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register_tool(CalculatorTool())
    registry.register_tool(DateTimeTool())
    registry.register_tool(KnowledgeSearchTool())
    registry.register_tool(SearchExternalFilesTool())
    registry.register_tool(GetExternalFileTool())
    registry.register_tool(SearchExternalMessagesTool())
    registry.register_tool(ListCalendarEventsTool())
    registry.register_tool(PublicAPIsTool())
    return registry


tool_registry = create_default_tool_registry()



def get_tool_registry() -> ToolRegistry:
    """Dependency provider returning active tool registry."""
    return tool_registry
