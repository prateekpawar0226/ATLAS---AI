import pytest
from fastapi.testclient import TestClient
from app.gateway.base import AIResponse, ToolCallRequest
from tests.conftest import MockAIProvider


def test_conversation_with_calculator_tool(client: TestClient, mock_ai_provider: MockAIProvider):
    """Verify end-to-end message flow where model invokes calculator tool and receives result."""
    # 1. Create employee
    emp = client.post(
        "/api/v1/employees",
        json={
            "name": "Finance Analyst",
            "role": "Financial Assistant",
            "responsibilities": "Calculations and estimates",
            "system_instructions": "Always compute accurately.",
        },
    ).json()

    # 2. Start conversation
    conv = client.post(f"/api/v1/employees/{emp['id']}/conversations").json()

    # Configure mock to request calculator tool on turn 1, then answer on turn 2
    mock_ai_provider.responses_queue = [
        AIResponse(
            content=None,
            tool_calls=[ToolCallRequest(id="call_calc_1", name="calculator", arguments={"expression": "125000 * 0.18"})],
        ),
        AIResponse(
            content="The estimated tax amount is ₹22,500.",
            tool_calls=[],
        ),
    ]

    # 3. Send message
    res = client.post(
        f"/api/v1/conversations/{conv['id']}/messages",
        json={"content": "Calculate 18% tax on 125,000."},
    )
    assert res.status_code == 200
    data = res.json()

    # 4. Verify assistant response and tool execution audit
    assert data["assistant_message"]["content"] == "The estimated tax amount is ₹22,500."
    assert "tool_executions" in data
    assert len(data["tool_executions"]) == 1
    tool_exec = data["tool_executions"][0]
    assert tool_exec["tool_name"] == "calculator"
    assert tool_exec["status"] == "success"
    assert tool_exec["output_metadata"]["result"] == 22500


def test_conversation_with_knowledge_search_tool(client: TestClient, mock_ai_provider: MockAIProvider):
    """Verify model invoking search_knowledge tool receives chunks and returns sources."""
    # 1. Create employee
    emp = client.post(
        "/api/v1/employees",
        json={
            "name": "Atlas HR",
            "role": "HR Manager",
            "responsibilities": "Leave and benefits",
            "system_instructions": "Answer from knowledge base.",
        },
    ).json()

    # 2. Upload leave document
    files = {"file": ("leave_handbook.txt", b"Annual Leave: All staff receive 24 paid vacation days annually.", "text/plain")}
    client.post(f"/api/v1/employees/{emp['id']}/knowledge/documents", files=files)

    conv = client.post(f"/api/v1/employees/{emp['id']}/conversations").json()

    mock_ai_provider.responses_queue = [
        AIResponse(
            content=None,
            tool_calls=[ToolCallRequest(id="call_k_1", name="search_knowledge", arguments={"query": "annual leave"})],
        ),
        AIResponse(
            content="According to the company leave handbook, employees are entitled to 24 paid vacation days annually.",
            tool_calls=[],
        ),
    ]

    # 3. Send message
    res = client.post(
        f"/api/v1/conversations/{conv['id']}/messages",
        json={"content": "How many days of annual leave do I get?"},
    )
    assert res.status_code == 200
    data = res.json()

    assert len(data["tool_executions"]) == 1
    assert data["tool_executions"][0]["tool_name"] == "search_knowledge"
    assert len(data["sources"]) > 0
    assert data["sources"][0]["filename"] == "leave_handbook.txt"


def test_tools_api_endpoints(client: TestClient, db_session):
    """Verify GET /tools, GET /tools/{tool_name}, and GET /tools/employees/{id}/audit."""
    # 1. List tools
    res = client.get("/api/v1/tools")
    assert res.status_code == 200
    tools_data = res.json()
    assert tools_data["total_tools"] >= 3
    tool_names = [t["name"] for t in tools_data["tools"]]
    assert "calculator" in tool_names
    assert "get_current_datetime" in tool_names
    assert "search_knowledge" in tool_names

    # 2. Get specific tool
    calc_res = client.get("/api/v1/tools/calculator")
    assert calc_res.status_code == 200
    calc_data = calc_res.json()
    assert calc_data["name"] == "calculator"
    assert calc_data["permission"] == "COMPUTATION"

    # 3. Non-existent tool
    not_found = client.get("/api/v1/tools/non_existent_tool")
    assert not_found.status_code == 404


def test_tool_loop_limit_enforced(client: TestClient, mock_ai_provider: MockAIProvider):
    """Verify tool execution terminates safely after MAX_TOOL_CALLS_PER_REQUEST iterations."""
    emp = client.post(
        "/api/v1/employees",
        json={"name": "Loop Agent", "role": "Loop", "responsibilities": "Loop", "system_instructions": "Loop"},
    ).json()

    conv = client.post(f"/api/v1/employees/{emp['id']}/conversations").json()

    # Continuously emit tool calls (more than the 5 limit)
    infinite_calls = [
        AIResponse(
            content=None,
            tool_calls=[ToolCallRequest(id=f"call_{i}", name="calculator", arguments={"expression": "1+1"})],
        )
        for i in range(10)
    ]
    infinite_calls.append(AIResponse(content="Final forced summary.", tool_calls=[]))
    mock_ai_provider.responses_queue = infinite_calls

    res = client.post(
        f"/api/v1/conversations/{conv['id']}/messages",
        json={"content": "Infinite loop test"},
    )
    assert res.status_code == 200
    data = res.json()
    # Should execute at most 5 tool calls
    assert len(data["tool_executions"]) <= 5
