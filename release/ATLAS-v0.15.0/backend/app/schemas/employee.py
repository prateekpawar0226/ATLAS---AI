from datetime import datetime
from typing import Optional, Literal
from pydantic import BaseModel, Field, ConfigDict, field_validator


class EmployeeBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120, description="Professional name of the AI Employee")
    role: str = Field(..., min_length=1, max_length=120, description="Job title / role (e.g., HR Specialist)")
    responsibilities: str = Field(..., min_length=1, description="Primary duties and domain scope")
    system_instructions: str = Field(..., min_length=1, description="Detailed behavioral rules and operational instructions")

    @field_validator("name", "role", "responsibilities", "system_instructions")
    @classmethod
    def validate_non_empty(cls, v: str) -> str:
        trimmed = v.strip()
        if not trimmed:
            raise ValueError("Field cannot be empty or only whitespace")
        return trimmed


class EmployeeCreate(EmployeeBase):
    pass


class EmployeeUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=120)
    role: Optional[str] = Field(None, min_length=1, max_length=120)
    responsibilities: Optional[str] = Field(None, min_length=1)
    system_instructions: Optional[str] = Field(None, min_length=1)
    status: Optional[Literal["active", "archived"]] = None

    @field_validator("name", "role", "responsibilities", "system_instructions", mode="before")
    @classmethod
    def validate_optional_non_empty(cls, v: Optional[str]) -> Optional[str]:
        if v is not None:
            trimmed = v.strip()
            if not trimmed:
                raise ValueError("Field cannot be empty or only whitespace")
            return trimmed
        return v


class EmployeeResponse(EmployeeBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: str
    created_at: datetime
    updated_at: datetime
