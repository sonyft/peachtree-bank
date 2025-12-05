"""
Audit Logging System

This module provides functionality for logging all actions in the system
for audit and compliance purposes.
"""

import json
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import Request
from app.models import AuditLog, AuditAction, User


def create_audit_log(
    db: Session,
    user: User,
    action: AuditAction,
    resource_type: str,
    resource_id: Optional[int] = None,
    old_values: Optional[Dict[str, Any]] = None,
    new_values: Optional[Dict[str, Any]] = None,
    request: Optional[Request] = None
) -> AuditLog:
    """
    Create an audit log entry.

    Args:
        db: Database session
        user: User who performed the action
        action: Type of action (CREATE, UPDATE, DELETE, etc.)
        resource_type: Type of resource (Transaction, User, etc.)
        resource_id: ID of the affected resource
        old_values: Dictionary of old values (before change)
        new_values: Dictionary of new values (after change)
        request: FastAPI request object for IP and user agent

    Returns:
        AuditLog: Created audit log entry
    """
    ip_address = None
    user_agent = None

    if request:
        # Get client IP address
        if request.client:
            ip_address = request.client.host
        # Get user agent
        user_agent = request.headers.get("user-agent", "")

    audit_log = AuditLog(
        user_id=user.id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        old_values=json.dumps(old_values) if old_values else None,
        new_values=json.dumps(new_values) if new_values else None,
        ip_address=ip_address,
        user_agent=user_agent
    )

    db.add(audit_log)
    db.commit()
    db.refresh(audit_log)

    return audit_log


def log_transaction_create(
    db: Session,
    user: User,
    transaction_id: int,
    transaction_data: Dict[str, Any],
    request: Optional[Request] = None
) -> AuditLog:
    """Log transaction creation."""
    return create_audit_log(
        db=db,
        user=user,
        action=AuditAction.CREATE,
        resource_type="Transaction",
        resource_id=transaction_id,
        new_values=transaction_data,
        request=request
    )


def log_transaction_update(
    db: Session,
    user: User,
    transaction_id: int,
    old_values: Dict[str, Any],
    new_values: Dict[str, Any],
    request: Optional[Request] = None
) -> AuditLog:
    """Log transaction update."""
    return create_audit_log(
        db=db,
        user=user,
        action=AuditAction.UPDATE,
        resource_type="Transaction",
        resource_id=transaction_id,
        old_values=old_values,
        new_values=new_values,
        request=request
    )


def log_user_login(
    db: Session,
    user: User,
    request: Optional[Request] = None
) -> AuditLog:
    """Log user login."""
    return create_audit_log(
        db=db,
        user=user,
        action=AuditAction.LOGIN,
        resource_type="User",
        resource_id=user.id,
        new_values={"username": user.username},
        request=request
    )


def log_user_logout(
    db: Session,
    user: User,
    request: Optional[Request] = None
) -> AuditLog:
    """Log user logout."""
    return create_audit_log(
        db=db,
        user=user,
        action=AuditAction.LOGOUT,
        resource_type="User",
        resource_id=user.id,
        new_values={"username": user.username},
        request=request
    )
