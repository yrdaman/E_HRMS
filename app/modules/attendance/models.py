from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
from app.auth.models import User # Import User to link to

class Attendance(Base):
    """
    Database Model for an Attendance Record.
    """
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    
    clock_in_time = Column(DateTime(timezone=True), server_default=func.now())
    clock_out_time = Column(DateTime(timezone=True), nullable=True)

    # Foreign key to link to the User table
    user_id = Column(Integer, ForeignKey("users.id"))

    # SQLAlchemy relationship to easily access the user
    # `back_populates` must match the name in the User model (which we'll add later, or it's fine without)
    user = relationship("User")