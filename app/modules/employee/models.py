from sqlalchemy import Column, Integer, String, Date, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.core.database import Base

class Employee(Base):
    """
    Database Model for an Employee.
    This is linked one-to-one with a User.
    """
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    department = Column(String, nullable=True)
    job_title = Column(String, nullable=True)
    start_date = Column(Date, nullable=True)
    is_active = Column(Boolean, default=True)
    salary = Column(Float, nullable=True)  # <-- ensure this exists in the model

    user = relationship("User", back_populates="employee")
    # Add relationship for payslips so mapper initialization succeeds
    payslips = relationship("Payslip", back_populates="employee", cascade="all, delete-orphan")