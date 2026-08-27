"""Swarm Multi-Agent Collaboration REST API Endpoints."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from app.auth.context import OrganizationContext
from app.auth.dependencies import get_current_org_context
from app.workflow.swarm import get_swarm_engine, SwarmDelegationEngine, SwarmExecution

router = APIRouter()


class DelegateSwarmRequest(BaseModel):
    goal: str = Field(..., min_length=3, description="High-level enterprise goal for multi-agent swarm collaboration")
    initiating_employee: Optional[str] = Field(default="Sophia Vance (Research Lead)", description="Lead employee initiating the swarm")


@router.post("/delegate", response_model=Dict[str, Any], status_code=status.HTTP_201_CREATED)
def delegate_swarm_task(
    payload: DelegateSwarmRequest,
    context: OrganizationContext = Depends(get_current_org_context),
    engine: SwarmDelegationEngine = Depends(get_swarm_engine),
):
    """Initiates autonomous multi-agent swarm task delegation across specialized AI employees."""
    execution = engine.delegate_swarm_task(
        organization_id=context.organization_id,
        goal=payload.goal,
        initiating_employee=payload.initiating_employee or "Sophia Vance (Research Lead)",
    )
    return {
        "id": execution.id,
        "organization_id": execution.organization_id,
        "initiating_employee_name": execution.initiating_employee_name,
        "overall_goal": execution.overall_goal,
        "status": execution.status.value,
        "sub_tasks": [
            {
                "id": st.id,
                "assigned_employee_id": st.assigned_employee_id,
                "assigned_employee_name": st.assigned_employee_name,
                "domain": st.domain,
                "objective": st.objective,
                "status": st.status,
                "output_summary": st.output_summary,
                "tools_used": st.tools_used,
                "confidence_score": st.confidence_score,
                "duration_ms": st.duration_ms,
            }
            for st in execution.sub_tasks
        ],
        "final_synthesis": execution.final_synthesis,
        "created_at": execution.created_at,
        "completed_at": execution.completed_at,
    }


@router.get("/executions", response_model=List[Dict[str, Any]])
def list_swarm_executions(
    context: OrganizationContext = Depends(get_current_org_context),
    engine: SwarmDelegationEngine = Depends(get_swarm_engine),
):
    """Lists past and active multi-agent swarm executions."""
    executions = engine.list_executions(organization_id=context.organization_id)
    return [
        {
            "id": ex.id,
            "organization_id": ex.organization_id,
            "initiating_employee_name": ex.initiating_employee_name,
            "overall_goal": ex.overall_goal,
            "status": ex.status.value,
            "sub_tasks_count": len(ex.sub_tasks),
            "final_synthesis": ex.final_synthesis,
            "created_at": ex.created_at,
            "completed_at": ex.completed_at,
        }
        for ex in executions
    ]
