from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.auth.service import create_user
from app.auth.models import User
from app.modules.employee.models import Employee
from app.modules.attendance.models import Attendance
from app.modules.leave.models import LeaveRequest
from app.modules.payroll.models import Payroll
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ----------------------------------------------------------------
# SEED DUMMY DATA
# ----------------------------------------------------------------

def seed_data():
    db: Session = SessionLocal()

    # ----------------------------
    # 1. USERS (Admin + Employee)
    # ----------------------------
    users = [
        {"email": "admin@test.com", "password": "admin123", "role": "admin"},
        {"email": "employee@test.com", "password": "employee123", "role": "employee"}
    ]

    for u in users:
        exists = db.query(User).filter(User.email == u["email"]).first()
        if not exists:
            create_user(db=db, user=u)

    # Fetch created users
    admin_user = db.query(User).filter(User.email == "admin@test.com").first()
    employee_user = db.query(User).filter(User.email == "employee@test.com").first()

    # ----------------------------
    # 2. EMPLOYEES
    # ----------------------------
    employees = [
        {
            "user_id": employee_user.id,
            "name": "John Employee",
            "email": "employee@test.com",
            "phone": "1234567890",
            "salary": 50000,
            "position": "Software Developer"
        },
        {
            "name": "Alice HR",
            "email": "alice@test.com",
            "phone": "9812345678",
            "salary": 60000,
            "position": "HR Manager"
        }
    ]

    for e in employees:
        exists = db.query(Employee).filter(Employee.email == e["email"]).first()
        if not exists:
            emp = Employee(**e)
            db.add(emp)

    db.commit()

    # Fetch employee IDs
    emp_list = db.query(Employee).all()
    first_emp = emp_list[0]

    # ----------------------------
    # 3. ATTENDANCE LOGS
    # ----------------------------
    today = datetime.now()

    attendance_data = []
    for i in range(5):  # last 5 days
        day = today - timedelta(days=i)
        attendance_data.append(
            Attendance(
                employee_id=first_emp.id,
                check_in=day.replace(hour=9, minute=0),
                check_out=day.replace(hour=17, minute=0)
            )
        )

    for a in attendance_data:
        exists = db.query(Attendance).filter(
            Attendance.employee_id == a.employee_id,
            Attendance.check_in == a.check_in
        ).first()
        if not exists:
            db.add(a)

    db.commit()

    # ----------------------------
    # 4. LEAVE REQUESTS
    # ----------------------------
    leave_data = [
        LeaveRequest(
            employee_id=first_emp.id,
            from_date=(today - timedelta(days=10)).date(),
            to_date=(today - timedelta(days=9)).date(),
            reason="Medical leave",
            status="approved"
        ),
        LeaveRequest(
            employee_id=first_emp.id,
            from_date=(today - timedelta(days=4)).date(),
            to_date=(today - timedelta(days=3)).date(),
            reason="Family event",
            status="pending"
        )
    ]

    for l in leave_data:
        exists = db.query(LeaveRequest).filter(
            LeaveRequest.employee_id == l.employee_id,
            LeaveRequest.from_date == l.from_date
        ).first()
        if not exists:
            db.add(l)

    db.commit()

    # ----------------------------
    # 5. PAYROLL ENTRIES
    # ----------------------------
    payroll_entry = Payroll(
        employee_id=first_emp.id,
        base_salary=first_emp.salary,
        deductions=2000,
        net_salary=first_emp.salary - 2000,
        period="January 2025"
    )

    exists = db.query(Payroll).filter(
        Payroll.employee_id == payroll_entry.employee_id,
        Payroll.period == payroll_entry.period
    ).first()

    if not exists:
        db.add(payroll_entry)

    db.commit()
    db.close()

    print("🔹 Dummy data inserted successfully!")


if __name__ == "__main__":
    seed_data()
