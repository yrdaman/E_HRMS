from sqlalchemy import Column, Integer, String, Date, ForeignKey, DateTime, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
from app.auth.models import User
from app.modules.employee.models import Employee

class Payslip(Base):
    __tablename__ = "payslips"

    id = Column(Integer, primary_key=True, index=True)
    employee_id = Column(Integer, ForeignKey("employees.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    period_start_date = Column(Date, nullable=False)
    period_end_date = Column(Date, nullable=False)
    
    base_salary = Column(Float, nullable=False)
    bonus = Column(Float, default=0.0)
    deductions = Column(Float, default=0.0) # For unpaid leave, etc.
    tax = Column(Float, default=0.0)
    net_salary = Column(Float, nullable=False)
    
    generated_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    employee = relationship("Employee", back_populates="payslips")
    user = relationship("User", back_populates="payslips")