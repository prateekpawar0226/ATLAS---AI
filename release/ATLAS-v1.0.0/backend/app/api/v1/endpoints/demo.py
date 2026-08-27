"""Demo mode workspace bundle endpoint."""

from typing import Dict, Any
from fastapi import APIRouter
from app.experience.demo_service import DemoWorkspaceService

router = APIRouter()


@router.get("/bundle", response_model=Dict[str, Any])
def get_demo_workspace_bundle():
    """Retrieve isolated synthetic workspace bundle for product demo mode."""
    return DemoWorkspaceService.get_demo_workspace_bundle()
