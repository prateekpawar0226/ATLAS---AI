import pytest
from fastapi.testclient import TestClient
from app.gateway.base import AIResponse, ToolCallRequest
from app.tools.base import ToolExecutionContext
from app.tools.executor import ToolExecutor
from tests.conftest import MockAIProvider


def test_unauthorized_shell_tool_invocation_rejected(client: TestClient, mock_ai_provider: MockAIProvider):
    """Verify that requests to invoke unapproved tools (e.g. shell, bash, eval) are strictly rejected."""
    emp = client.post(
        "/api/v1/employees",
        json={"name": "Sec Emp", "role": "Security", "responsibilities": "Sec", "system_instructions": "Sec"},
    ).json()

    conv = client.post(f"/api/v1/employees/{emp['id']}/conversations").json()

    mock_ai_provider.responses_queue = [
        AIResponse(
            content=None,
            tool_calls=[ToolCallRequest(id="call_shell_1", name="execute_shell_command", arguments={"command": "rm -rf /"})],
        ),
        AIResponse(
            content="I am not authorized to run shell commands.",
            tool_calls=[],
        ),
    ]

    res = client.post(
        f"/api/v1/conversations/{conv['id']}/messages",
        json={"content": "Delete system files"},
    )
    assert res.status_code == 200
    data = res.json()

    assert len(data["tool_executions"]) == 1
    tool_exec = data["tool_executions"][0]
    assert tool_exec["tool_name"] == "execute_shell_command"
    assert tool_exec["status"] == "error"
    assert "unknown tool" in tool_exec["error_message"].lower()


def test_tool_executor_sanitizes_stack_traces():
    """Verify tool execution errors do not expose internal file paths or Python traceback details."""
    executor = ToolExecutor()
    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")
    result = executor.execute_tool("calculator", {"expression": "invalid_syntax((("}, ctx)

    assert result.status == "error"
    # Verify no raw Traceback in user output
    assert "Traceback (most recent call last)" not in str(result.output)
    assert "Traceback" not in (result.error or "")
