from fastapi import FastAPI, Depends
from app.auth import router as auth_router
from app.auth import schemas as auth_schemas  # <-- added
from app.auth.dependencies import get_current_user, is_admin
from app.auth.models import User
from app.core.database import engine

# --- IMPORT YOUR NEW MODULES ---
from app.modules.employee import router as employee_router
from app.modules.attendance import router as attendance_router
from app.modules.leave import router as leave_router # <-- Added this
from app.modules.payroll import router as payroll_router  # <-- Added payroll router import

app = FastAPI(
    title="E-HRMS Backend",
    description="Backend API for the E-Human Resource Management System",
    version="0.1.0"
)
# --- CORS Middleware ---
from fastapi.middleware.cors import CORSMiddleware

origins = [
    "http://localhost:3000",
    "http://localhost:5173",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_create_tables():
    from app.auth.models import Base as AuthBase
    from app.modules.employee.models import Base as EmployeeBase
    from app.modules.attendance.models import Base as AttendanceBase
    from app.modules.leave.models import Base as LeaveBase
    from app.modules.payroll.models import Base as PayrollBase  # <-- Added payroll Base
    AuthBase.metadata.create_all(bind=engine)
    EmployeeBase.metadata.create_all(bind=engine)
    AttendanceBase.metadata.create_all(bind=engine)
    LeaveBase.metadata.create_all(bind=engine)
    PayrollBase.metadata.create_all(bind=engine)  # <-- Create payroll tables
# ---

# --- Include Routers ---
app.include_router(auth_router.router)
app.include_router(
    employee_router.router,
    prefix="/modules/employee",
    tags=["Employee Management"]
)
app.include_router(
    attendance_router.router,
    prefix="/modules/attendance",
    tags=["Attendance Management"]
)
# --- ADD YOUR LEAVE ROUTER ---
app.include_router(
    leave_router.router,
    prefix="/modules/leave", # All routes will start with this
    tags=["Leave Management"] # Group in docs
)
# --- ADD PAYROLL ROUTER ---
app.include_router(
    payroll_router.router,
    prefix="/modules/payroll",
    tags=["Payroll Management"]
)


# --- Root and Test Endpoints ---
@app.get("/")
def read_root():
    return {"message": "Welcome to the E-HRMS API"}

@app.get("/test-protected", response_model=auth_schemas.UserRead)
def test_protected_route(current_user: User = Depends(get_current_user)):
    """
    A test endpoint to check if authentication is working.
    """
    return current_user

@app.get("/test-admin", response_model=auth_schemas.UserRead)
def test_admin_route(current_user: User = Depends(is_admin)):
    """
    A test endpoint to check if Admin role is working.
    """

    return current_user
