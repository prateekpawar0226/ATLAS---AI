from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, ConfigDict
from app.schemas.employee import EmployeeResponse
from app.schemas.message import MessageResponse


class ConversationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    employee_id: str
    created_at: datetime
    updated_at: datetime
    employee: Optional[EmployeeResponse] = None
    messages: Optional[List[MessageResponse]] = None
