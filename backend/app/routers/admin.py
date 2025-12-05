"""
Admin Router

This module provides admin-only endpoints for:
- User management (list, update roles, create users)
- Audit log viewing
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.models import User, UserRole
from app.schemas import UserResponse, UserRegisterRequest, PaginatedUserResponse
from app.core.dependencies import get_current_user
from app.core.rbac import require_admin
from app.core.security import hash_password
from app.core.rate_limit import RATE_LIMITS

router = APIRouter()


@router.get("/users", response_model=dict)
async def list_all_users(
    request: Request,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search by username or email"),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    List all users with pagination and search.

    Only accessible by admin users.

    Args:
        page: Page number
        page_size: Items per page
        search: Search term for username or email
        current_user: Authenticated admin user
        db: Database session

    Returns:
        dict: Paginated list of users
    """
    # Build base query
    query = db.query(User)

    # Apply search filter
    if search:
        query = query.filter(
            (User.username.ilike(f"%{search}%")) |
            (User.email.ilike(f"%{search}%"))
        )

    # Sort by created_at descending
    query = query.order_by(desc(User.created_at))

    # Get total count
    total = query.count()

    # Apply pagination
    offset = (page - 1) * page_size
    users = query.offset(offset).limit(page_size).all()

    # Convert SQLAlchemy users to Pydantic UserResponse schemas
    user_responses = [UserResponse.model_validate(user) for user in users]

    # Calculate pagination metadata
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "items": user_responses,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_previous": page > 1
    }


@router.patch("/users/{user_id}/role", response_model=UserResponse)
async def update_user_role(
    request: Request,
    user_id: int,
    role: str = Query(..., pattern="^(admin|user|viewer)$", description="New role for the user"),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Update a user's role.

    Only accessible by admin users.

    Args:
        user_id: ID of the user to update
        role: New role (admin, user, viewer)
        current_user: Authenticated admin user
        db: Database session

    Returns:
        UserResponse: Updated user
    """
    # Find user
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Prevent admin from changing their own role
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change your own role"
        )

    # Update role
    old_role = user.role
    user.role = role
    db.commit()
    db.refresh(user)

    # Log audit trail
    from app.core.audit import create_audit_log, AuditAction
    create_audit_log(
        db=db,
        user=current_user,
        action=AuditAction.UPDATE,
        resource_type="User",
        resource_id=user.id,
        old_values={"role": old_role},
        new_values={"role": role},
        request=request
    )

    # Convert SQLAlchemy user to Pydantic UserResponse schema
    return UserResponse.model_validate(user)


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    request: Request,
    user_data: UserRegisterRequest,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Create a new user (admin only).

    Only accessible by admin users.

    Args:
        user_data: User registration information
        current_user: Authenticated admin user
        db: Database session

    Returns:
        UserResponse: The created user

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
        role=UserRole.USER.value  # Default role for new users
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Log audit trail
    from app.core.audit import create_audit_log, AuditAction
    create_audit_log(
        db=db,
        user=current_user,
        action=AuditAction.CREATE,
        resource_type="User",
        resource_id=new_user.id,
        new_values={
            "username": new_user.username,
            "email": new_user.email,
            "full_name": new_user.full_name,
            "role": new_user.role
        },
        request=request
    )

    # Convert SQLAlchemy user to Pydantic UserResponse schema
    return UserResponse.model_validate(new_user)


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Get details of a specific user.

    Only accessible by admin users.

    Args:
        user_id: User ID
        current_user: Authenticated admin user
        db: Database session

    Returns:
        UserResponse: User details
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Convert SQLAlchemy user to Pydantic UserResponse schema
    return UserResponse.model_validate(user)
