from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from . import schemas, service, models
from app.core.database import get_db
from app.auth.dependencies import get_current_user, is_hr_or_admin
from app.auth.models import User as AuthUser
from app.modules.employee.service import get_employee_by_id # Import service from employee module

router = APIRouter()

# --- Endpoint for HR/Admin to generate a payslip ---
@router.post("/generate/{employee_id}", response_model=schemas.PayslipRead, status_code=status.HTTP_201_CREATED)
def generate_payslip_for_employee(
    employee_id: int,
    payslip_in: schemas.PayslipInput, # Get start/end dates from request body
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(is_hr_or_admin)
):
    """
    Generate a new payslip for a specific employee for a given period.
    """
    # Get the employee (this will 404 if not found)
    employee = get_employee_by_id(db, employee_id)
    
    # Check if a payslip already exists for this exact period
    existing = db.query(models.Payslip).filter(
        models.Payslip.employee_id == employee_id,
        models.Payslip.period_start_date == payslip_in.start_date,
        models.Payslip.period_end_date == payslip_in.end_date
    ).first()
    
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="A payslip already exists for this exact period."
        )

    return service.generate_payslip(
        db=db,
        employee=employee,
        period_start=payslip_in.start_date,
        period_end=payslip_in.end_date
    )

# --- Endpoints for Employees to see their own payslips ---
@router.get("/me", response_model=List[schemas.PayslipRead])
def read_my_payslips(
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user)
):
    """
    Get a list of all payslips for the currently logged-in user.
    """
    return service.get_payslips_for_user(db, user_id=current_user.id)

# --- Endpoints for HR/Admin to see all payslips ---
@router.get("/{payslip_id}", response_model=schemas.PayslipRead)
def read_payslip_by_id(
    payslip_id: int,
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(is_hr_or_admin)
):
    """
    Get a specific payslip by its ID.
    (HR/Admin only)
    """
    return service.get_payslip_by_id(db, payslip_id)