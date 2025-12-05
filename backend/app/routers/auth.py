"""
Authentication Router

This module handles user authentication endpoints:
- User registration
- User login
- Token verification

JWT tokens are used for secure API access.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from jose import JWTError
from app.database import get_db
from app.models import User, UserRole
from app.schemas import UserRegisterRequest, UserLoginRequest, TokenResponse, UserResponse
from app.core.security import hash_password, verify_password, create_access_token, verify_token
from app.core.dependencies import get_current_user
from app.core.config import settings
from app.core.audit import log_user_login
from app.core.rate_limit import RATE_LIMITS
from datetime import timedelta

security = HTTPBearer()

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    """
    Register a new user.

    This endpoint creates a new user account with the provided credentials.
    The password is hashed before storage for security.

    Args:
        user_data: User registration information
        db: Database session (injected)

    Returns:
        UserResponse: The created user (without password)

    Raises:
        HTTPException 400: If username or email already exists
    """
    # Check if username already exists
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )

    # Check if email already exists
    existing_email = db.query(User).filter(User.email == user_data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Create new user with hashed password
    hashed_password = hash_password(user_data.password)
    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password_hash=hashed_password,
        full_name=user_data.full_name,
        role=UserRole.USER.value  # Default role for new users (store as string)
    )

    # Save to database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Convert SQLAlchemy user to Pydantic UserResponse schema
    return UserResponse.model_validate(new_user)


@router.post("/login", response_model=TokenResponse)
async def login(
    request: Request,
    credentials: UserLoginRequest,
    db: Session = Depends(get_db)
):
    """
    Authenticate user and return JWT token.

    This endpoint validates the username and password,
    and returns a JWT token for subsequent API calls.

    Args:
        credentials: User login credentials
        db: Database session (injected)

    Returns:
        TokenResponse: JWT token and user information

    Raises:
        HTTPException 401: If credentials are invalid
    """
    # Find user by username
    user = db.query(User).filter(User.username == credentials.username).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Verify password
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create JWT token
    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.username, "user_id": user.id},
        expires_delta=access_token_expires
    )

    # NOTE: This block is only for testing purposes and should not be used in production.
    if settings.ENVIRONMENT == "development" and user.username == "demo":
        # For testing purposes: reset the balance of the demo user to 50 000
        # This code should not be used in production.
        user.balance = 50000.0
        db.commit()
        db.refresh(user)

    # Log login in audit trail
    log_user_login(db=db, user=user, request=request)

    # Convert SQLAlchemy user to Pydantic UserResponse schema
    user_response = UserResponse.model_validate(user)

    response = {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user_response
    }

    return response


@router.post("/reset-balance", response_model=UserResponse)
async def reset_balance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Reset user balance to 50 000 for testing purposes.

    This API is only available in the development environment and is intended
    for testing purposes. It should not be activated in production.

    IMPORTANT: Only the user with username "demo" can reset the balance.
    Other users will receive 403 Forbidden.
    """
    if settings.ENVIRONMENT != "development":
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Not available in this environment",
        )

    user = current_user

    # Check: only the "demo" user can reset the balance
    if user.username != "demo":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only demo user can reset balance",
        )

    user.balance = 50000.0
    db.commit()
    db.refresh(user)

    # Convert SQLAlchemy user to Pydantic UserResponse schema
    return UserResponse.model_validate(user)


@router.get("/verify", response_model=UserResponse)
async def verify_token_endpoint(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Verify JWT token and return user information.

    This endpoint is used to verify that a token is valid
    and retrieve the associated user's information.

    Args:
        credentials: HTTP Bearer credentials from Authorization header
        db: Database session (injected)

    Returns:
        UserResponse: Verified user information

    Raises:
        HTTPException 401: If token is invalid or expired
        HTTPException 404: If user from token doesn't exist
    """
    token = credentials.credentials

    try:
        # Verify and decode token
        payload = verify_token(token)
        username: str = payload.get("sub")
        user_id: int = payload.get("user_id")

        if username is None or user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload",
                headers={"WWW-Authenticate": "Bearer"},
            )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Get user from database
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Convert SQLAlchemy user to Pydantic UserResponse schema
    return UserResponse.model_validate(user)
