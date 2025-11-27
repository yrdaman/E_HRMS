from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from . import schemas, service
from app.core.database import get_db
from app.auth.dependencies import get_current_user, is_hr_or_admin
from app.auth.models import User as AuthUser # Import the auth User model

# Create a new router for this module
router = APIRouter()

@router.post("/clock-in", response_model=schemas.AttendanceRead, status_code=status.HTTP_201_CREATED)
def clock_in(
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user)
):
    """
    Clock in the currently authenticated user.
    """
    return service.clock_in(db=db, user=current_user)

@router.post("/clock-out", response_model=schemas.AttendanceRead)
def clock_out(
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user)
):
    """
    Clock out the currently authenticated user.
    """
    return service.clock_out(db=db, user=current_user)

@router.get("/me", response_model=List[schemas.AttendanceRead])
def get_my_attendance_history(
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user)
):
    """
    Get the attendance history for the currently authenticated user.
    """
    return service.get_user_attendance_history(db=db, user_id=current_user.id)

@router.get("/all", response_model=List[schemas.AttendanceRead])
def get_all_users_attendance(
    db: Session = Depends(get_db),
    admin_user: AuthUser = Depends(is_hr_or_admin) # Secured endpoint
):
    """
    Get all attendance records for all users. (HR and Admin only)
    """
    return service.get_all_attendance(db=db)