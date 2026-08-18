from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.employee import EmployeeCreate, EmployeeUpdate, EmployeeResponse
from app.schemas.conversation import ConversationResponse
from app.services.employee_service import EmployeeService
from app.services.conversation_service import ConversationService

router = APIRouter()


@router.post(
    "",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create AI Employee",
    description="Registers a new AI Employee with role, responsibilities, and system instructions.",
)
def create_employee(
    employee_in: EmployeeCreate,
    db: Session = Depends(get_db),
):
    try:
        return EmployeeService.create_employee(db=db, employee_in=employee_in)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create employee.",
        ) from exc


@router.get(
    "",
    response_model=List[EmployeeResponse],
    status_code=status.HTTP_200_OK,
    summary="List AI Employees",
    description="Retrieves a list of AI Employees with optional status filtering ('active', 'archived').",
)
def list_employees(
    status: Optional[str] = Query(None, description="Filter by status ('active', 'archived')"),
    db: Session = Depends(get_db),
):
    return EmployeeService.list_employees(db=db, status=status)


@router.get(
    "/{employee_id}",
    response_model=EmployeeResponse,
    status_code=status.HTTP_200_OK,
    summary="Get AI Employee",
    description="Retrieves details for a specific AI Employee.",
)
def get_employee(
    employee_id: str,
    db: Session = Depends(get_db),
):
    employee = EmployeeService.get_employee(db=db, employee_id=employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id '{employee_id}' not found.",
        )
    return employee


@router.patch(
    "/{employee_id}",
    response_model=EmployeeResponse,
    status_code=status.HTTP_200_OK,
    summary="Update AI Employee",
    description="Updates attributes of an existing AI Employee.",
)
def update_employee(
    employee_id: str,
    employee_in: EmployeeUpdate,
    db: Session = Depends(get_db),
):
    employee = EmployeeService.update_employee(
        db=db,
        employee_id=employee_id,
        employee_in=employee_in,
    )
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id '{employee_id}' not found.",
        )
    return employee


@router.delete(
    "/{employee_id}",
    response_model=EmployeeResponse,
    status_code=status.HTTP_200_OK,
    summary="Archive AI Employee",
    description="Archives an AI Employee. Archived employees cannot start new conversations.",
)
def archive_employee(
    employee_id: str,
    db: Session = Depends(get_db),
):
    employee = EmployeeService.archive_employee(db=db, employee_id=employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id '{employee_id}' not found.",
        )
    return employee


@router.post(
    "/{employee_id}/conversations",
    response_model=ConversationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create Conversation for Employee",
    description="Initiates a new conversation session for an active AI Employee.",
)
def create_employee_conversation(
    employee_id: str,
    db: Session = Depends(get_db),
):
    employee = EmployeeService.get_employee(db=db, employee_id=employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id '{employee_id}' not found.",
        )

    try:
        return ConversationService.create_conversation(db=db, employee_id=employee_id)
    except ValueError as val_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(val_err),
        ) from val_err


@router.get(
    "/{employee_id}/conversations",
    response_model=List[ConversationResponse],
    status_code=status.HTTP_200_OK,
    summary="List Employee Conversations",
    description="Retrieves all conversations associated with an AI Employee.",
)
def list_employee_conversations(
    employee_id: str,
    db: Session = Depends(get_db),
):
    employee = EmployeeService.get_employee(db=db, employee_id=employee_id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Employee with id '{employee_id}' not found.",
        )
    return ConversationService.list_conversations(db=db, employee_id=employee_id)
