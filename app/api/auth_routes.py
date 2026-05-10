"""Authentication routes - Register and Login endpoints."""
from datetime import timedelta
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db import get_db
from app.schemas import UserCreate, UserLogin, UserResponse, TokenResponse
from app.services.user_service import UserService
from app.core.security import create_access_token
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    responses={
        201: {"description": "User successfully registered"},
        400: {"description": "Invalid input data"},
        409: {"description": "Email or username already exists"}
    }
)
def register(user_create: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user.
    
    - **email**: Valid email address (must be unique)
    - **username**: Unique username (min 3 chars)
    - **password**: Password (min 8 chars)
    """
    user = UserService.create_user(db, user_create)
    return user


@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    summary="Login user and get JWT token",
    responses={
        200: {"description": "Login successful, JWT token returned"},
        401: {"description": "Invalid credentials"},
        400: {"description": "Invalid input data"}
    }
)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Login with username and password to get JWT token.
    
    Returns:
    - **access_token**: JWT token to use in Authorization header
    - **token_type**: Always "bearer"
    - **user**: User information
    
    Use the token in the Authorization header for protected endpoints:
    ```
    Authorization: Bearer <token>
    ```
    """
    # Authenticate user
    user = UserService.authenticate_user(db, credentials.username, credentials.password)
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id), "email": user.email},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }
