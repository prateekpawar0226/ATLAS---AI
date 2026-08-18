import pytest
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.models.conversation import Conversation
from app.models.tool_execution import ToolExecution
from app.tools.base import BaseTool, ToolDefinition, ToolExecutionContext, ToolPermission, ToolRiskLevel
from app.tools.executor import ToolExecutor
from app.tools.registry import ToolRegistry


class OversizedOutputTool(BaseTool):
    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="oversized_tool",
            description="Generates huge output",
            permission=ToolPermission.COMPUTATION,
            parameters_schema={"type": "object"},
        )

    def execute(self, arguments, context):
        return {"data": "X" * 30000}


def test_tool_executor_unknown_tool_returns_error():
    """Verify executor handles unknown tools safely without throwing unhandled exceptions."""
    executor = ToolExecutor(registry=ToolRegistry())
    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")
    result = executor.execute_tool("fake_tool", {}, ctx)

    assert result.status == "error"
    assert "unknown tool" in result.error.lower()
    assert "fake_tool" in result.error


def test_tool_executor_input_length_limit():
    """Verify arguments exceeding MAX_TOOL_INPUT_LENGTH are rejected."""
    executor = ToolExecutor()
    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")
    huge_args = {"expression": "1 + " * 3000}
    result = executor.execute_tool("calculator", huge_args, ctx)

    assert result.status == "error"
    assert "exceeds maximum allowed length" in result.error


def test_tool_executor_output_truncation():
    """Verify output exceeding limit is safely truncated."""
    reg = ToolRegistry()
    reg.register_tool(OversizedOutputTool())
    executor = ToolExecutor(registry=reg)

    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1")
    result = executor.execute_tool("oversized_tool", {}, ctx)

    assert result.status == "success"
    assert result.output.get("truncated") is True


def test_tool_executor_db_audit_logging(db_session: Session):
    """Verify tool execution persists an audit record in the tool_executions table."""
    emp = Employee(name="Audit Emp", role="Auditor", responsibilities="Audit", system_instructions="Audit", status="active")
    db_session.add(emp)
    db_session.commit()

    conv = Conversation(employee_id=emp.id)
    db_session.add(conv)
    db_session.commit()

    executor = ToolExecutor()
    ctx = ToolExecutionContext(employee_id=emp.id, conversation_id=conv.id, db_session=db_session)
    result = executor.execute_tool("calculator", {"expression": "25 * 4"}, ctx)

    assert result.status == "success"
    assert result.output["result"] == 100

    # Query DB for audit record
    audit = db_session.query(ToolExecution).filter(ToolExecution.conversation_id == conv.id).first()
    assert audit is not None
    assert audit.tool_name == "calculator"
    assert audit.status == "success"
    assert audit.input_metadata["expression"] == "25 * 4"
    assert audit.output_metadata["result"] == 100
    assert audit.duration_ms >= 0.0


def test_tool_executor_secret_redaction_in_audit(db_session: Session):
    """Verify potential secrets in input arguments are redacted in audit records."""
    emp = Employee(name="Secret Emp", role="Security", responsibilities="Sec", system_instructions="Sec", status="active")
    db_session.add(emp)
    db_session.commit()
    conv = Conversation(employee_id=emp.id)
    db_session.add(conv)
    db_session.commit()

    executor = ToolExecutor()
    ctx = ToolExecutionContext(employee_id=emp.id, conversation_id=conv.id, db_session=db_session)
    executor.execute_tool("calculator", {"expression": "1+1", "api_key": "secret_value_12345"}, ctx)

    audit = db_session.query(ToolExecution).filter(ToolExecution.conversation_id == conv.id).first()
    assert audit.input_metadata["api_key"] == "[REDACTED]"
