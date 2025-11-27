from sqlalchemy.orm import Session
from sqlalchemy import and_
from sqlalchemy.sql import func
from . import models
from app.auth.models import User
from fastapi import HTTPException, status
from datetime import date, datetime

def get_todays_attendance(db: Session, user_id: int) -> models.Attendance | None:
    """
    Fetches the attendance record for a specific user for today.
    """
    # Get the start of today
    today_start = datetime.combine(date.today(), datetime.min.time())
    
    return db.query(models.Attendance).filter(
        models.Attendance.user_id == user_id,
        models.Attendance.clock_in_time >= today_start
    ).first()

def clock_in(db: Session, user: User) -> models.Attendance:
    """
    Clocks in a user. Creates a new attendance record.
    """
    # 1. Check if user is already clocked in today
    existing_attendance = get_todays_attendance(db, user.id)
    
    if existing_attendance and not existing_attendance.clock_out_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You are already clocked in."
        )

    # 2. Create new attendance record
    new_attendance = models.Attendance(user_id=user.id)
    db.add(new_attendance)
    db.commit()
    db.refresh(new_attendance)
    return new_attendance

def clock_out(db: Session, user: User) -> models.Attendance:
    """
    Clocks out a user. Updates their existing attendance record.
    """
    # 1. Find today's attendance record
    attendance_record = get_todays_attendance(db, user.id)

    # 2. Check if user is not clocked in
    if not attendance_record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="You have not clocked in today."
        )
        
    # 3. Check if user is already clocked out
    if attendance_record.clock_out_time:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already clocked out."
        )

    # 4. Update the clock-out time
    attendance_record.clock_out_time = func.now()
    db.commit()
    db.refresh(attendance_record)
    return attendance_record

def get_user_attendance_history(db: Session, user_id: int) -> list[models.Attendance]:
    """
    Gets all attendance records for a specific user.
    """
    return db.query(models.Attendance).filter(models.Attendance.user_id == user_id).all()

def get_all_attendance(db: Session) -> list[models.Attendance]:
    """
    Gets all attendance records for all users (Admin/HR only).
    """
    return db.query(models.Attendance).all()