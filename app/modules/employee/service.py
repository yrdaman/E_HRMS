from sqlalchemy.orm import Session, joinedload
from . import models, schemas
from app.auth import service as auth_service
from app.auth import models as auth_models
from fastapi import HTTPException, status

# --- Employee CRUD Services ---

def create_employee(db: Session, employee: schemas.EmployeeCreate) -> models.Employee:
    """
    Service to create a new employee.
    This is a "transaction" that does two things:
    1. Creates a User for login.
    2. Creates an Employee profile linked to that user.
    """
    # 1. Check if user already exists
    db_user = auth_service.get_user_by_email(db, email=employee.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # 2. Hash the password
    hashed_password = auth_service.get_password_hash(employee.password)
    
    # 3. Create the User object
    new_user_data = auth_models.User(
        email=employee.email,
        hashed_password=hashed_password,
        role=employee.role
    )
    
    # Add to session
    db.add(new_user_data)
    
    # Commit to get the new_user.id
    # In a real app, you might wrap this in one big try/except
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create user: {e}")
        
    db.refresh(new_user_data)

    # 4. Create the Employee object, linking it to the new User
    new_employee_data = models.Employee(
        user_id=new_user_data.id,
        first_name=employee.first_name,
        last_name=employee.last_name,
        department=employee.department,
        job_title=employee.job_title,
        start_date=employee.start_date
    )
    
    db.add(new_employee_data)
    
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        # Clean up the user we just created if employee creation fails
        db.delete(new_user_data)
        db.commit()
        raise HTTPException(status_code=500, detail=f"Failed to create employee profile: {e}")

    db.refresh(new_employee_data)
    
    return new_employee_data


def get_employee_by_id(db: Session, employee_id: int) -> models.Employee | None:
    """Service to get a single employee by their Employee ID."""
    return db.query(models.Employee).options(joinedload(models.Employee.user)).filter(models.Employee.id == employee_id).first()

def get_employee_by_user_id(db: Session, user_id: int) -> models.Employee | None:
    """Service to get a single employee by their User ID."""
    return db.query(models.Employee).options(joinedload(models.Employee.user)).filter(models.Employee.user_id == user_id).first()


def get_all_employees(db: Session, skip: int = 0, limit: int = 100) -> list[models.Employee]:
    """Service to get a list of all employees with pagination."""
    return db.query(models.Employee).options(joinedload(models.Employee.user)).offset(skip).limit(limit).all()


def update_employee(
    db: Session, 
    employee_id: int, 
    employee_in: schemas.EmployeeUpdate
) -> models.Employee | None:
    """Service to update an employee's details."""
    db_employee = get_employee_by_id(db, employee_id)
    if not db_employee:
        return None
    
    # Get the update data as a dictionary
    update_data = employee_in.dict(exclude_unset=True)
    
    # Update the fields
    for key, value in update_data.items():
        setattr(db_employee, key, value)
        
    db.add(db_employee)
    db.commit()
    db.refresh(db_employee)
    return db_employee


def delete_employee(db: Session, employee_id: int) -> models.Employee | None:
    """
    Service to delete an employee.
    This also deletes their associated User login.
    """
    db_employee = get_employee_by_id(db, employee_id)
    if not db_employee:
        return None
    
    # Get the associated user
    db_user = db.query(auth_models.User).filter(auth_models.User.id == db_employee.user_id).first()

    # Delete employee first (due to foreign key)
    db.delete(db_employee)
    
    # Then delete the user
    if db_user:
        db.delete(db_user)
        
    db.commit()
    return db_employee
