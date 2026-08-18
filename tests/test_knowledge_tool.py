import pytest
from sqlalchemy.orm import Session
from app.models.employee import Employee
from app.services.document_service import DocumentService
from app.tools.base import ToolExecutionContext, ToolValidationError, ToolExecutionError
from app.tools.builtin.knowledge_tool import KnowledgeSearchTool


@pytest.fixture
def knowledge_tool():
    return KnowledgeSearchTool()


def test_knowledge_search_tool_execution(db_session: Session, knowledge_tool: KnowledgeSearchTool):
    """Verify search_knowledge tool retrieves relevant chunks with proper source metadata."""
    # 1. Create Employee
    emp = Employee(
        name="Atlas Knowledge Specialist",
        role="Researcher",
        responsibilities="Company policies",
        system_instructions="Search accurately.",
        status="active",
    )
    db_session.add(emp)
    db_session.commit()

    # 2. Upload document
    doc_content = b"Expense Reimbursement Policy: Travel expenses up to $500 per day do not require VP pre-approval."
    DocumentService.upload_document(
        session=db_session,
        employee_id=emp.id,
        filename="travel_expense_policy.txt",
        file_bytes=doc_content,
        mime_type="text/plain",
    )

    # 3. Execute KnowledgeSearchTool
    context = ToolExecutionContext(employee_id=emp.id, conversation_id="conv-1", db_session=db_session)
    res = knowledge_tool.execute({"query": "What is the travel expense policy?", "top_k": 3}, context)

    assert "results" in res
    assert res["results_count"] > 0
    first_result = res["results"][0]
    assert first_result["filename"] == "travel_expense_policy.txt"
    assert "Expense Reimbursement" in first_result["content"]
    assert "similarity" in first_result
    assert "embedding" not in first_result  # Never expose raw vectors


def test_knowledge_search_tool_employee_isolation(db_session: Session, knowledge_tool: KnowledgeSearchTool):
    """Verify search_knowledge strictly isolates retrieval by employee_id."""
    emp_a = Employee(name="Emp A", role="HR", responsibilities="A", system_instructions="A", status="active")
    emp_b = Employee(name="Emp B", role="DevOps", responsibilities="B", system_instructions="B", status="active")
    db_session.add_all([emp_a, emp_b])
    db_session.commit()

    # Upload secret to Emp A
    DocumentService.upload_document(
        session=db_session,
        employee_id=emp_a.id,
        filename="secret_a.txt",
        file_bytes=b"Top secret internal strategy for Project Alpha exclusively.",
        mime_type="text/plain",
    )

    # Search with Emp B's context
    context_b = ToolExecutionContext(employee_id=emp_b.id, conversation_id="conv-b", db_session=db_session)
    res_b = knowledge_tool.execute({"query": "Project Alpha secret"}, context_b)

    assert res_b["results_count"] == 0
    assert len(res_b["results"]) == 0


def test_knowledge_search_tool_validation(knowledge_tool: KnowledgeSearchTool):
    """Verify tool parameter validation and error handling."""
    ctx = ToolExecutionContext(employee_id="emp-1", conversation_id="conv-1", db_session=None)
    with pytest.raises(ToolExecutionError):
        knowledge_tool.execute({"query": "test"}, ctx)

    with pytest.raises(ToolValidationError):
        knowledge_tool.execute({"query": ""}, ctx)
