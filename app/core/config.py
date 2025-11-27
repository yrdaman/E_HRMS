from pydantic import BaseSettings
import os

class Settings(BaseSettings):
    """
    Loads configuration settings from environment variables.
    Create a .env file in the root directory (ehrms_project/.env)
    to store these values.
    """
    # Database URL
    DATABASE_URL: str = "postgresql://postgres:1907@localhost/e_hrms"
    
    # JWT Settings
    JWT_SECRET_KEY: str = "your_super_secret_random_key_here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 # Token will expire in 60 minutes

    class Config:
        # This makes BaseSettings load from a .env file
        env_file = ".env"

# Create a single instance to be imported by other files
settings = Settings()

