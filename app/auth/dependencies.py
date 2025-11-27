from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from . import schemas, service, models
from app.core.config import settings
from app.core.database import get_db

# This tells FastAPI that the token should be fetched from the
# URL "/auth/login". This MUST match your login endpoint's URL.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

async def get_current_user(
    token: str = Depends(oauth2_scheme), 
    db: Session = Depends(get_db)
) -> models.User:
    """
    This is the core security dependency.
    1. It takes the token from the request's Authorization header.
    2. It decodes the JWT to get the user's email ("sub").
    3. It fetches that user from the database.
    4. It returns the User object.
    If any step fails, it raises a 401 Unauthorized error.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decode the JWT
        payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.ALGORITHM])
        email: str = payload.get("sub") # "sub" is the standard claim for the subject (user)
        if email is None:
            raise credentials_exception
        token_data = schemas.TokenData(email=email)
    except JWTError:
        raise credentials_exception
    
    # Get the user from the database
    user = service.get_user_by_email(db, email=token_data.email)
    if user is None:
        raise credentials_exception
    
    return user


# --- Role-Based Dependencies ---
# These dependencies *depend on* get_current_user,
# creating a chain of security checks.

async def is_admin(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    """
    Dependency to check if the current user is an Admin.
    Raises 403 Forbidden if not.
    """
    if current_user.role != "Admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Operation not permitted: Admin access required"
        )
    return current_user

async def is_hr_or_admin(
    current_user: models.User = Depends(get_current_user)
) -> models.User:
    """
    Dependency to check if the current user is HR or Admin.
    Raises 403 Forbidden if not.
    """
    if current_user.role not in ["Admin", "HR"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Operation not permitted: HR or Admin access required"
        )
    return current_user

