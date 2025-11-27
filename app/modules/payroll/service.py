from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, func, extract
from . import models, schemas
from app.auth.models import User
from app.modules.employee.models import Employee
from app.modules.leave.models import LeaveRequest
from fastapi import HTTPException, status
from typing import List, Tuple
from datetime import date, timedelta # <-- Import timedelta
import calendar

# --- Private Helper Functions for Calculation ---

def _get_days_in_month(year: int, month: int) -> int:
    """Helper to get the total number of days in a specific month."""
    return calendar.monthrange(year, month)[1]

def _calculate_leave_deductions(
    db: Session,
    employee: Employee,
    period_start: date,
    period_end: date
) -> Tuple[int, float]:
    """
    Calculates deductions for approved, unpaid leave.
    Returns (total_leave_days, total_deduction_amount).
    """
    # Find all approved leave requests that overlap with this pay period
    approved_leave = db.query(LeaveRequest).filter(
        LeaveRequest.user_id == employee.user_id,
        LeaveRequest.status == 'approved',
        LeaveRequest.start_date <= period_end,
        LeaveRequest.end_date >= period_start
    ).all()

    if not employee.salary or employee.salary <= 0:
        return 0, 0.0 # Cannot calculate deductions without a salary

    # --- LOGIC FIX ---
    # The daily rate should be based on the total days in that specific month,
    # not the number of days in the pay period.
    total_days_in_month = _get_days_in_month(period_start.year, period_start.month)
    if total_days_in_month == 0:
         total_days_in_month = 30 # Fallback
         
    monthly_salary = employee.salary / 12
    daily_rate = monthly_salary / total_days_in_month
    # --- END FIX ---

    total_leave_days = 0
    total_deduction = 0.0

    for leave in approved_leave:
        # Find the overlapping days between the leave and the pay period
        overlap_start = max(leave.start_date, period_start)
        overlap_end = min(leave.end_date, period_end)
        
        # Calculate leave days within the period
        leave_days = (overlap_end - overlap_start).days + 1
        if leave_days > 0:
            total_leave_days += leave_days
            total_deduction += (leave_days * daily_rate)

    return total_leave_days, round(total_deduction, 2)

# --- Public Service Functions ---

def generate_payslip(
    db: Session,
    employee: Employee,
    period_start: date,
    period_end: date
) -> models.Payslip:
    """
    Generates a single payslip for an employee for a given period.
    """
    if not employee.salary or employee.salary <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Employee {employee.first_name} does not have a valid salary set."
        )

    # --- LOGIC FIX ---
    # 1. Calculate correct daily rate and pro-rated base salary
    # --- NEW LOGIC TO HANDLE CROSS-MONTH PAY PERIODS ---
    
    pro_rated_base_salary = 0.0
    total_deductions = 0.0
    monthly_salary = round(employee.salary / 12, 2)
    
    # Get all approved leave dates in this period
    approved_leave_days_set = set()
    approved_leave_requests = db.query(LeaveRequest).filter(
        LeaveRequest.user_id == employee.user_id,
        LeaveRequest.status == 'approved',
        LeaveRequest.start_date <= period_end,
        LeaveRequest.end_date >= period_start
    ).all()
    
    for leave in approved_leave_requests:
        current_leave_day = max(leave.start_date, period_start) # Start from period start
        end_leave_day = min(leave.end_date, period_end) # End at period end
        while current_leave_day <= end_leave_day:
            approved_leave_days_set.add(current_leave_day)
            current_leave_day += timedelta(days=1)

    # Iterate day by day through the pay period
    current_day = period_start
    while current_day <= period_end:
        # Get the correct daily rate for the *current day's month*
        days_in_current_month = _get_days_in_month(current_day.year, current_day.month)
        if days_in_current_month == 0:
            days_in_current_month = 30 # Fallback
            
        daily_rate = monthly_salary / days_in_current_month
        
        # Add to the base salary for this day
        pro_rated_base_salary += daily_rate
        
        # If this day was an approved leave day, add to deductions
        if current_day in approved_leave_days_set:
            total_deductions += daily_rate
            
        current_day += timedelta(days=1)
        
    pro_rated_base_salary = round(pro_rated_base_salary, 2)
    total_deductions = round(total_deductions, 2)
    # --- END NEW LOGIC ---

    # 2. Calculate Deductions (e.g., unpaid leave)
    # leave_days, deductions = _calculate_leave_deductions(db, employee, period_start, period_end)

    # 3. Calculate Bonus (hardcoded for now)
    bonus = 0.0 # You could add logic here

    # 4. Calculate Tax (simple 10% flat tax for this demo)
    taxable_income = pro_rated_base_salary - total_deductions + bonus
    tax = round(taxable_income * 0.10, 2)
    if tax < 0:
        tax = 0.0

    # 5. Calculate Net Salary
    net_salary = round(taxable_income - tax, 2)

    # 6. Create and save the payslip
    db_payslip = models.Payslip(
        employee_id=employee.id,
        user_id=employee.user_id,
        period_start_date=period_start,
        period_end_date=period_end,
        base_salary=pro_rated_base_salary, # Use the pro-rated salary
        deductions=total_deductions,
        bonus=bonus,
        tax=tax,
        net_salary=net_salary
    )
    db.add(db_payslip)
    db.commit()
    db.refresh(db_payslip)

    # --- EAGER LOADING FIX ---
    # Re-fetch with the relationships loaded before returning
    return get_payslip_by_id(db, db_payslip.id)

def get_payslips_for_user(db: Session, user_id: int) -> List[models.Payslip]:
    """
    Gets all payslips for a specific user.
    """
    # --- EAGER LOADING FIX ---
    return db.query(models.Payslip).options(
        joinedload(models.Payslip.employee).joinedload(Employee.user)
    ).filter(models.Payslip.user_id == user_id).order_by(models.Payslip.period_start_date.desc()).all()

def get_payslip_by_id(db: Session, payslip_id: int) -> models.Payslip:
    """
    Gets a single payslip by its ID.
    """
    # --- EAGER LOADING FIX ---
    payslip = db.query(models.Payslip).options(
        joinedload(models.Payslip.employee).joinedload(Employee.user)
    ).filter(models.Payslip.id == payslip_id).first()

    if not payslip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payslip not found")
    return payslip