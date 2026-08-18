from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.employee import Employee
from app.models.tool_execution import ToolExecution
from app.schemas.tool import (
    ToolDefinitionResponse,
    ToolListResponse,
    ToolExecutionAuditResponse,
    ToolExecutionAuditListResponse,
)
from app.tools.registry import ToolRegistry, get_tool_registry

router = APIRouter()


@router.get(
    "",
    response_model=ToolListResponse,
    status_code=status.HTTP_200_OK,
    summary="List Registered Tools",
    description="Returns metadata, parameter schemas, and permissions for all registered tools.",
)
def list_tools(
    enabled_only: bool = Query(True, description="Filter for only enabled tools"),
    registry: ToolRegistry = Depends(get_tool_registry),
):
    definitions = registry.list_definitions(enabled_only=enabled_only)
    return {
        "tools": definitions,
        "total_tools": len(definitions),
    }


@router.get(
    "/{tool_name}",
    response_model=ToolDefinitionResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Tool Definition",
    description="Retrieves the contract, parameter schema, and permission classification for a specific tool.",
)
def get_tool(
    tool_name: str,
    registry: ToolRegistry = Depends(get_tool_registry),
):
    tool = registry.get_tool(tool_name)
    if not tool:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Tool '{tool_name}' not found.",
        )
    return tool.definition


@router.get(
    "/employees/{employee_id}/audit",
    response_model=ToolExecutionAuditListResponse,
    status_code=status.HTTP_200_OK,
    summary="Get Employee Tool Execution Audits",
    description="Retrieves audited tool executions associated with a specific AI employee.",
)
def get_employee_tool_audits(
    employee_id: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    employee = db.query(Employee).filter(Employee.id == employee_id).first()
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id '{employee_id}' not found.",
        )

    query = db.query(ToolExecution).filter(ToolExecution.employee_id == employee_id)
    total = query.count()
    items = query.order_by(ToolExecution.created_at.desc()).offset(offset).limit(limit).all()

    return {
        "items": items,
        "total": total,
    }
