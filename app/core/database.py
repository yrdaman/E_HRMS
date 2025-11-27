from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

# The connection string to your PostgreSQL database
SQLALCHEMY_DATABASE_URL = settings.DATABASE_URL

# The engine is the main entry point for SQLAlchemy
engine = create_engine(SQLALCHEMY_DATABASE_URL)

# SessionLocal is the class we will use to create DB sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the class your database models will inherit from
Base = declarative_base()

# --- Dependency ---
# This function is a "dependency" that your API endpoints will call.
# It ensures that a database session is created for each request
# and properly closed afterward, even if an error occurs.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

