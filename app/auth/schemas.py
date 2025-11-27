from pydantic import BaseModel, EmailStr

# --- User ---
class UserCreate(BaseModel):
    email: EmailStr
    password: str
    role: str = "Employee"

class UserLogin(BaseModel):
    username: EmailStr
    password: str

# --- ADD THIS NEW SCHEMA ---
class UserRead(BaseModel):
    """
    Pydantic model for safely reading a user's public info.
    """
    id: int
    email: EmailStr
    role: str

    class Config:
        orm_mode = True # Replaces orm_mode = True

# --- Token ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: str | None = None
