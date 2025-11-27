from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from app.core.database import Base

class User(Base):
    """
    MODIFIED
    Database model for a User.
    We added the 'employee_details' relationship.
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, default="Employee")

    # This attribute name must match Employee.user.back_populates value
    employee = relationship("Employee", back_populates="user", uselist=False)
    # Add Payslip relationship so mapper initialization succeeds
    # Matches back_populates="user" used in payroll.models.Payslip
    payslips = relationship("Payslip", back_populates="user", cascade="all, delete-orphan")
