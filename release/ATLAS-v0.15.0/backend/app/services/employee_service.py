from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate, EmployeeUpdate
from app.core.logging import logger


class EmployeeService:
    """Service handling lifecycle and operations for AI Employees with multi-tenant scoping."""

    @staticmethod
    def create_employee(
        db: Session,
        employee_in: EmployeeCreate,
        organization_id: Optional[str] = None,
        user_id: Optional[str] = None,
    ) -> Employee:
        """Creates a new AI Employee scoped to an organization."""
        db_employee = Employee(
            organization_id=organization_id,
            created_by_user_id=user_id,
            name=employee_in.name,
            role=employee_in.role,
            responsibilities=employee_in.responsibilities,
            system_instructions=employee_in.system_instructions,
            status="active",
        )
        db.add(db_employee)
        db.commit()
        db.refresh(db_employee)
        logger.info(
            "Created AI Employee '%s' (id=%s, role=%s, org=%s)",
            db_employee.name,
            db_employee.id,
            db_employee.role,
            organization_id,
        )
        return db_employee

    @staticmethod
    def get_employee(db: Session, employee_id: str, organization_id: Optional[str] = None) -> Optional[Employee]:
        """Retrieves an employee by ID, scoped to an organization if provided."""
        query = db.query(Employee).filter(Employee.id == employee_id)
        if organization_id:
            query = query.filter(Employee.organization_id == organization_id)
        return query.first()

    @staticmethod
    def list_employees(
        db: Session,
        status: Optional[str] = None,
        organization_id: Optional[str] = None,
    ) -> List[Employee]:
        """Lists employees, optionally filtered by status and tenant organization."""
        query = db.query(Employee)
        if organization_id:
            query = query.filter(Employee.organization_id == organization_id)
        if status:
            query = query.filter(Employee.status == status)
        return query.order_by(Employee.created_at.desc()).all()

    @staticmethod
    def update_employee(
        db: Session,
        employee_id: str,
        employee_in: EmployeeUpdate,
        organization_id: Optional[str] = None,
    ) -> Optional[Employee]:
        """Updates attributes of an existing AI Employee."""
        db_employee = EmployeeService.get_employee(db, employee_id, organization_id=organization_id)
        if not db_employee:
            return None

        update_data = employee_in.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_employee, field, value)

        db.commit()
        db.refresh(db_employee)
        logger.info("Updated AI Employee %s (status=%s)", db_employee.id, db_employee.status)
        return db_employee

    @staticmethod
    def archive_employee(
        db: Session,
        employee_id: str,
        organization_id: Optional[str] = None,
    ) -> Optional[Employee]:
        """Archives an employee by setting status to 'archived'."""
        db_employee = EmployeeService.get_employee(db, employee_id, organization_id=organization_id)
        if not db_employee:
            return None

        db_employee.status = "archived"
        db.commit()
        db.refresh(db_employee)
        logger.info("Archived AI Employee %s", db_employee.id)
        return db_employee
