from pydantic import BaseModel, EmailStr
from datetime import date
from typing import Optional
from app.auth.schemas import UserRead # Import the fixed UserRead

# --- Employee Schemas ---

class EmployeeCreate(BaseModel):
    """
    Schema for creating a new employee.
    This will also create a new User.
    """
    email: EmailStr
    password: str
    role: str = "Employee"
    first_name: str
    last_name: str
    department: Optional[str] = None
    job_title: Optional[str] = None
    start_date: Optional[date] = None
    
    # --- ADD THIS LINE ---
    salary: Optional[float] = None

class EmployeeUpdate(BaseModel):
    """
    Schema for updating an existing employee.
    All fields are optional.
    """
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    department: Optional[str] = None
    job_title: Optional[str] = None
    start_date: Optional[date] = None
    is_active: Optional[bool] = None

    # --- ADD THIS LINE ---
    salary: Optional[float] = None

# --- EmployeeRead Schema ---
class EmployeeRead(BaseModel):
    """
    Schema for reading employee data.
    This includes the nested User data.
    """
    id: int
    user_id: int
    first_name: str
    last_name: str
    department: Optional[str] = None
    job_title: Optional[str] = None
    start_date: Optional[date] = None
    is_active: bool
    
    # --- ADD THIS LINE ---
    salary: Optional[float] = None
    
    # This will automatically pull from the 'user' relationship
    # and format it using the UserRead schema.
    user: UserRead 

    class Config:
        orm_mode = True # This tells Pydantic to read from ORM models