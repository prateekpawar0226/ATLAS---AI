import pytest
from app.tools.base import BaseTool, ToolDefinition, ToolExecutionContext, ToolPermission, ToolRiskLevel
from app.tools.registry import ToolRegistry, ToolRegistryError, tool_registry


class CustomTestTool(BaseTool):
    def __init__(self, name="custom_tool"):
        self._definition = ToolDefinition(
            name=name,
            description="Custom test tool description",
            permission=ToolPermission.COMPUTATION,
            risk_level=ToolRiskLevel.LOW,
            parameters_schema={"type": "object", "properties": {"val": {"type": "integer"}}},
            enabled=True,
        )

    @property
    def definition(self) -> ToolDefinition:
        return self._definition

    def execute(self, arguments, context):
        return {"output": arguments.get("val", 0) * 2}


def test_default_tool_registry_contains_phase4_tools():
    """Verify standard default tool registry has calculator, datetime, and knowledge tools."""
    tools = tool_registry.list_tools()
    names = [t.definition.name for t in tools]
    assert "calculator" in names
    assert "get_current_datetime" in names
    assert "search_knowledge" in names


def test_tool_registry_register_and_lookup():
    """Verify custom tool registration and lookup."""
    reg = ToolRegistry()
    tool = CustomTestTool("tool_alpha")
    reg.register_tool(tool)

    assert reg.get_tool("tool_alpha") is tool
    assert reg.get_tool("non_existent_tool") is None
    assert len(reg.list_tools()) == 1


def test_tool_registry_duplicate_registration_rejection():
    """Verify registering a tool with an existing name raises ToolRegistryError."""
    reg = ToolRegistry()
    reg.register_tool(CustomTestTool("duplicate_name"))

    with pytest.raises(ToolRegistryError):
        reg.register_tool(CustomTestTool("duplicate_name"))


def test_tool_registry_openai_format_export():
    """Verify tool schemas are exported correctly in OpenAI tool calling format."""
    reg = ToolRegistry()
    reg.register_tool(CustomTestTool("test_math"))

    schemas = reg.get_openai_tool_definitions()
    assert len(schemas) == 1
    assert schemas[0]["type"] == "function"
    assert schemas[0]["function"]["name"] == "test_math"
    assert "parameters" in schemas[0]["function"]
