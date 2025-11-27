from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# This is the Pydantic schema for returning attendance data
# We add orm_mode = True so it can read from the database model
class AttendanceRead(BaseModel):
    """
    Schema for reading/returning attendance data.
    """
    id: int
    user_id: int
    clock_in_time: datetime
    clock_out_time: Optional[datetime] = None

    class Config:
        orm_mode = True