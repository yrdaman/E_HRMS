from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from . import schemas, service
from app.core.database import get_db
from app.auth.dependencies import get_current_user, is_hr_or_admin, is_admin
from app.auth.models import User as AuthUser # Import the auth User model

router = APIRouter()

@router.post("/", response_model=schemas.EmployeeRead, status_code=status.HTTP_201_CREATED)
def create_new_employee(
    employee: schemas.EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(is_hr_or_admin)
):
    """
    Create a new employee and their associated user login.
    - Accessible only by: **HR, Admin**
    """
    created = service.create_employee(db=db, employee=employee)
    return schemas.EmployeeRead.from_orm(created)


@router.get("/", response_model=List[schemas.EmployeeRead])
def read_all_employees(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    # Security: Only HR or Admin can see the full list
    current_user: AuthUser = Depends(is_hr_or_admin)
):
    """
    Retrieve all employees.
    - Accessible only by: **HR, Admin**
    """
    employees = service.get_all_employees(db, skip=skip, limit=limit)
    return [schemas.EmployeeRead.from_orm(e) for e in employees]


@router.get("/me", response_model=schemas.EmployeeRead)
def read_current_employee_me(
    db: Session = Depends(get_db),
    # Security: Any logged-in user can access this
    current_user: AuthUser = Depends(get_current_user)
):
    """
    Retrieve the profile for the currently logged-in user.
    - Accessible by: **Employee, HR, Admin**
    """
    employee = service.get_employee_by_user_id(db, user_id=current_user.id)
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee profile not found for this user."
        )
    return schemas.EmployeeRead.from_orm(employee)


@router.get("/{employee_id}", response_model=schemas.EmployeeRead)
def read_one_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    # Security: Any logged-in user can try
    current_user: AuthUser = Depends(get_current_user)
):
    """
    Retrieve a specific employee by their Employee ID.
    - **HR/Admin** can see anyone.
    - **Employee** can only see their own profile.
    """
    db_employee = service.get_employee_by_id(db, employee_id=employee_id)
    if db_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # --- Role-Based Access Logic ---
    if current_user.role == "Employee" and db_employee.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this profile"
        )
    
    return schemas.EmployeeRead.from_orm(db_employee)


@router.put("/{employee_id}", response_model=schemas.EmployeeRead)
def update_existing_employee(
    employee_id: int,
    employee_in: schemas.EmployeeUpdate,
    db: Session = Depends(get_db),
    # Security: Only HR or Admin can update
    current_user: AuthUser = Depends(is_hr_or_admin)
):
    """
    Update an employee's profile.
    - Accessible only by: **HR, Admin**
    """
    db_employee = service.update_employee(db, employee_id, employee_in)
    if db_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return schemas.EmployeeRead.from_orm(db_employee)


@router.delete("/{employee_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_existing_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    # Security: Only Admin can delete profiles
    current_user: AuthUser = Depends(is_admin)
):
    """
    Delete an employee and their user login.
    - Accessible only by: **Admin**
    """
    db_employee = service.delete_employee(db, employee_id)
    if db_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    # No content is returned, as per HTTP 204
    return None