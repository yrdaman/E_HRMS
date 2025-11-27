from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from . import schemas, service
from app.core.database import get_db
from app.auth.dependencies import get_current_user, is_hr_or_admin
from app.auth.models import User as AuthUser

router = APIRouter()

# --- Endpoints for all authenticated users ---

@router.post("/", response_model=schemas.LeaveRequestRead, status_code=status.HTTP_201_CREATED)
def create_leave_request(
    request_in: schemas.LeaveRequestCreate,
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user)
):
    """
    Create a new leave request for the currently logged-in user.
    """
    return service.create_leave_request(db=db, user=current_user, request=request_in)

@router.get("/me", response_model=List[schemas.LeaveRequestRead])
def get_my_leave_requests(
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user)
):
    """
    Get all leave requests for the currently logged-in user.
    """
    return service.get_user_leave_requests(db=db, user_id=current_user.id)

# --- Endpoints for HR and Admins only ---

@router.get("/all", response_model=List[schemas.LeaveRequestRead])
def get_all_requests(
    db: Session = Depends(get_db),
    manager_user: AuthUser = Depends(is_hr_or_admin)
):
    """
    Get all leave requests from all users. (HR/Admin Only)
    """
    return service.get_all_leave_requests(db=db)

@router.get("/pending", response_model=List[schemas.LeaveRequestRead])
def get_pending_requests(
    db: Session = Depends(get_db),
    manager_user: AuthUser = Depends(is_hr_or_admin)
):
    """
    Get all 'pending' leave requests. (HR/Admin Only)
    """
    return service.get_pending_leave_requests(db=db)

@router.put("/{request_id}/approve", response_model=schemas.LeaveRequestRead)
def approve_request(
    request_id: int,
    db: Session = Depends(get_db),
    manager_user: AuthUser = Depends(is_hr_or_admin)
):
    """
    Approve a specific leave request. (HR/Admin Only)
    """
    return service.approve_leave_request(db=db, request_id=request_id, manager=manager_user)

@router.put("/{request_id}/reject", response_model=schemas.LeaveRequestRead)
def reject_request(
    request_id: int,
    db: Session = Depends(get_db),
    manager_user: AuthUser = Depends(is_hr_or_admin)
):
    """
    Reject a specific leave request. (HR/Admin Only)
    """
    return service.reject_leave_request(db=db, request_id=request_id, manager=manager_user)