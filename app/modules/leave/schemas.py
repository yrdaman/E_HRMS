from pydantic import BaseModel, constr
from datetime import date, datetime
from typing import Optional
from app.auth.schemas import UserRead # Import UserRead to nest it

# This is the schema for a user creating a new request
class LeaveRequestCreate(BaseModel):
    start_date: date
    end_date: date
    reason: constr(min_length=1)  # type: ignore # Ensure reason is not empty

    # Add a validator to ensure end_date is after start_date
    @classmethod
    def validate_dates(cls, values):
        if 'start_date' in values and 'end_date' in values:
            if values['end_date'] < values['start_date']:
                raise ValueError("End date must be after start date")
        return values

# This is the main schema for reading a leave request
# It includes nested data about the user who requested it
class LeaveRequestRead(BaseModel):
    id: int
    user_id: int
    start_date: date
    end_date: date
    reason: str
    status: str
    requested_at: datetime
    manager_id: Optional[int] = None
    
    # Nest the user's public info
    requester: UserRead 

    class Config:
        orm_mode = True