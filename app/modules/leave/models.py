from sqlalchemy import Column, Integer, String, Date, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
from app.auth.models import User # Import User to link to

class LeaveRequest(Base):
    """
    Database Model for a Leave Request.
    """
    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)
    
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)
    reason = Column(String, nullable=False)
    
    # Status can be: 'pending', 'approved', 'rejected'
    status = Column(String, nullable=False, default='pending')
    
    # Track when the request was made
    requested_at = Column(DateTime(timezone=True), server_default=func.now())

    # Foreign key to link to the User table
    user_id = Column(Integer, ForeignKey("users.id"))
    
    # Optional: who approved/rejected it
    manager_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # SQLAlchemy relationships
    requester = relationship("User", foreign_keys=[user_id])
    manager = relationship("User", foreign_keys=[manager_id])