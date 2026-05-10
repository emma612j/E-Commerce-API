"""User service layer - Business logic for user operations."""
from sqlalchemy.orm import Session
from app.models import User
from app.schemas import UserCreate
from app.core.security import hash_password, verify_password
from app.core import ConflictException, NotFoundException, UnauthorizedException


class UserService:
    """Service for user-related business logic."""
    
    @staticmethod
    def create_user(db: Session, user_create: UserCreate) -> User:
        """
        Create a new user.
        
        Args:
            db: Database session
            user_create: User creation schema
            
        Returns:
            Created User object
            
        Raises:
            ConflictException: If email or username already exists
        """
        # Check if email already exists
        existing_email = db.query(User).filter(User.email == user_create.email).first()
        if existing_email:
            raise ConflictException(f"Email '{user_create.email}' already registered")
        
        # Check if username already exists
        existing_username = db.query(User).filter(User.username == user_create.username).first()
        if existing_username:
            raise ConflictException(f"Username '{user_create.username}' already taken")
        
        # Create new user
        db_user = User(
            email=user_create.email,
            username=user_create.username,
            hashed_password=hash_password(user_create.password)
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user
    
    @staticmethod
    def authenticate_user(db: Session, username: str, password: str) -> User:
        """
        Authenticate a user by username and password.
        
        Args:
            db: Database session
            username: Username
            password: Plain text password
            
        Returns:
            Authenticated User object
            
        Raises:
            UnauthorizedException: If credentials are invalid
        """
        user = db.query(User).filter(User.username == username).first()
        
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Invalid username or password")
        
        if not user.is_active:
            raise UnauthorizedException("User account is inactive")
        
        return user
    
    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User:
        """
        Get user by ID.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            User object
            
        Raises:
            NotFoundException: If user not found
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise NotFoundException(f"User with ID {user_id} not found")
        return user
