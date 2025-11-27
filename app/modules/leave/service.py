from sqlalchemy.orm import Session, joinedload
from . import models, schemas
from app.auth.models import User
from fastapi import HTTPException, status
from typing import List

# --- Reusable function to get a single request ---
# We use joinedload to eagerly load the user info and avoid bugs
def get_leave_request_by_id(db: Session, request_id: int) -> models.LeaveRequest:
    db_request = db.query(models.LeaveRequest).options(
        joinedload(models.LeaveRequest.requester)
    ).filter(models.LeaveRequest.id == request_id).first()
    
    if not db_request:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Leave request not found")
    return db_request

# --- Service for Employees ---

def create_leave_request(db: Session, user: User, request: schemas.LeaveRequestCreate) -> models.LeaveRequest:
    """
    Creates a new leave request for the given user.
    """
    if request.end_date < request.start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="End date must be after start date"
        )
        
    db_request = models.LeaveRequest(
        user_id=user.id,
        start_date=request.start_date,
        end_date=request.end_date,
        reason=request.reason,
        status="pending"
    )
    db.add(db_request)
    db.commit()
    db.refresh(db_request)
    # Eagerly load the 'requester' (user) relationship before returning
    return get_leave_request_by_id(db, db_request.id)

def get_user_leave_requests(db: Session, user_id: int) -> List[models.LeaveRequest]:
    """
    Gets all leave requests for a specific user.
    """
    return db.query(models.LeaveRequest).options(
        joinedload(models.LeaveRequest.requester)
    ).filter(models.LeaveRequest.user_id == user_id).all()

# --- Services for Managers (HR/Admin) ---

def get_all_leave_requests(db: Session) -> List[models.LeaveRequest]:
    """
    Gets all leave requests from all users. (Admin/HR only)
    """
    return db.query(models.LeaveRequest).options(
        joinedload(models.LeaveRequest.requester)
    ).all()

def get_pending_leave_requests(db: Session) -> List[models.LeaveRequest]:
    """
    Gets all leave requests that are still 'pending'. (Admin/HR only)
    """
    return db.query(models.LeaveRequest).options(
        joinedload(models.LeaveRequest.requester)
    ).filter(models.LeaveRequest.status == 'pending').all()

def approve_leave_request(db: Session, request_id: int, manager: User) -> models.LeaveRequest:
    """
    Approves a leave request. (Admin/HR only)
    """
    db_request = get_leave_request_by_id(db, request_id)
    
    if db_request.status != 'pending':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Request has already been {db_request.status}"
        )
        
    db_request.status = 'approved'
    db_request.manager_id = manager.id
    db.commit()
    db.refresh(db_request)
    return db_request

def reject_leave_request(db: Session, request_id: int, manager: User) -> models.LeaveRequest:
    """
    Rejects a leave request. (Admin/HR only)
    """
    db_request = get_leave_request_by_id(db, request_id)
    
    if db_request.status != 'pending':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Request has already been {db_request.status}"
        )
        
    db_request.status = 'rejected'
    db_request.manager_id = manager.id
    db.commit()
    db.refresh(db_request)
    return db_request