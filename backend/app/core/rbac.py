"""
Role-Based Access Control (RBAC) System

This module provides RBAC functionality for controlling access to endpoints
based on user roles (admin, user, viewer).
"""

from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.dependencies import get_current_user
from app.database import get_db
from app.models import User, UserRole


class Permission:
    """Permission constants for different actions."""
    # Transaction permissions
    CREATE_TRANSACTION = "transactions:create"
    READ_TRANSACTION = "transactions:read"
    UPDATE_TRANSACTION = "transactions:update"
    DELETE_TRANSACTION = "transactions:delete"

    # User permissions
    READ_USER = "users:read"
    UPDATE_USER = "users:update"
    DELETE_USER = "users:delete"

    # Admin permissions
    MANAGE_USERS = "admin:manage_users"
    VIEW_AUDIT_LOGS = "admin:view_audit_logs"
    RESET_BALANCE = "admin:reset_balance"


# Role to permissions mapping
ROLE_PERMISSIONS = {
    UserRole.ADMIN: [
        Permission.CREATE_TRANSACTION,
        Permission.READ_TRANSACTION,
        Permission.UPDATE_TRANSACTION,
        Permission.DELETE_TRANSACTION,
        Permission.READ_USER,
        Permission.UPDATE_USER,
        Permission.DELETE_USER,
        Permission.MANAGE_USERS,
        Permission.VIEW_AUDIT_LOGS,
        Permission.RESET_BALANCE,
    ],
    UserRole.USER: [
        Permission.CREATE_TRANSACTION,
        Permission.READ_TRANSACTION,
        Permission.UPDATE_TRANSACTION,
    ],
    UserRole.VIEWER: [
        Permission.READ_TRANSACTION,
        Permission.READ_USER,
    ],
}


def has_permission(user: User, permission: str) -> bool:
    """
    Check if user has a specific permission based on their role.

    Args:
        user: User object
        permission: Permission string to check

    Returns:
        bool: True if user has permission, False otherwise
    """
    # Convert string role to UserRole enum if needed
    user_role = user.role
    if isinstance(user_role, str):
        try:
            user_role = UserRole(user_role)
        except ValueError:
            user_role = UserRole.USER  # Default to USER if invalid

    user_permissions = ROLE_PERMISSIONS.get(user_role, [])
    return permission in user_permissions


def require_permission(permission: str):
    """
    Dependency factory to require a specific permission.

    Args:
        permission: Required permission string

    Returns:
        Dependency function that checks permission
    """
    def permission_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ) -> User:
        if not has_permission(current_user, permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission denied: {permission} required"
            )
        return current_user

    return permission_checker


def require_role(allowed_roles: List[UserRole]):
    """
    Dependency factory to require specific roles.

    Args:
        allowed_roles: List of allowed roles

    Returns:
        Dependency function that checks role
    """
    def role_checker(
        current_user: User = Depends(get_current_user),
        db: Session = Depends(get_db)
    ) -> User:
        # Convert string role to UserRole enum if needed
        user_role = current_user.role
        if isinstance(user_role, str):
            try:
                user_role = UserRole(user_role)
            except ValueError:
                user_role = UserRole.USER  # Default to USER if invalid

        if user_role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in allowed_roles]}"
            )
        return current_user

    return role_checker


# Common role dependencies
require_admin = require_role([UserRole.ADMIN])
require_user_or_admin = require_role([UserRole.USER, UserRole.ADMIN])
