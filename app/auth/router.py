from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from . import schemas, service, models
from app.core.database import get_db, engine

# This line tells SQLAlchemy to create all the tables defined
# using the 'Base' class (like our 'User' model).
# In a production app, you'd use a migration tool like Alembic.
models.Base.metadata.create_all(bind=engine)


router = APIRouter(
    prefix="/auth", # All routes in this file will start with /auth
    tags=["Authentication"] # Group these endpoints in the /docs
)

@router.post("/register", response_model=schemas.Token)
def register_user(
    user_in: schemas.UserCreate, 
    db: Session = Depends(get_db)
):
    """
    A temporary endpoint to create a new user (Admin, HR, Employee).
    This helps you test your login system.
    It also immediately logs in the new user and returns a token.
    """
    # Check if user already exists
    db_user = service.get_user_by_email(db, email=user_in.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash the password
    hashed_password = service.get_password_hash(user_in.password)
    
    # Create the new user object
    db_user = models.User(
        email=user_in.email, 
        hashed_password=hashed_password, 
        role=user_in.role
    )
    
    # Save to database
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Create an access token and return it
    access_token = service.create_access_token(data={"sub": db_user.email})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/login", response_model=schemas.Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(get_db)
):
    """
    The main login endpoint.
    It uses OAuth2PasswordRequestForm, which means the client
    must send 'username' and 'password' in a form-data body.
    """
    # 1. Find the user by email (which is the 'username' in the form)
    user = service.get_user_by_email(db, email=form_data.username)
    
    # 2. Check if user exists and password is correct
    if not user or not service.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. Create and return a new JWT token
    access_token = service.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

