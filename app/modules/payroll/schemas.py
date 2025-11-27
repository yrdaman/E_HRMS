from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional
from app.modules.employee.schemas import EmployeeRead # Import EmployeeRead

# This is the input schema for generating a payslip
class PayslipInput(BaseModel):
    start_date: date
    end_date: date
    
    # Validator to check dates
    @classmethod
    def validate_dates(cls, values):
        if 'start_date' in values and 'end_date' in values:
            if values['end_date'] < values['start_date']:
                raise ValueError("End date must be after start date")
        return values

# This is the full schema for reading a generated payslip
class PayslipRead(BaseModel):
    id: int
    employee_id: int
    user_id: int
    period_start_date: date
    period_end_date: date
    base_salary: float
    bonus: Optional[float] = 0.0
    deductions: Optional[float] = 0.0
    tax: float
    net_salary: float
    generated_at: datetime
    
    # Nest the employee's public info
    employee: EmployeeRead 

    class Config:
        orm_mode = True