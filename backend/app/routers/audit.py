"""
Audit Log Router

This module provides endpoints for viewing audit logs.
Only accessible by admin users.
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models import AuditLog, User, AuditAction
from app.core.dependencies import get_current_user
from app.core.rbac import require_admin
from app.core.rate_limit import RATE_LIMITS

router = APIRouter()


@router.get("/", response_model=dict)
async def list_audit_logs(
    request: Request,
    action: Optional[AuditAction] = Query(None, description="Filter by action"),
    resource_type: Optional[str] = Query(None, description="Filter by resource type"),
    user_id: Optional[int] = Query(None, description="Filter by user ID"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("date", pattern="^(date|action|resource_type)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    List audit logs with filtering, sorting, and pagination.

    Only accessible by admin users.

    Args:
        action: Filter by action type
        resource_type: Filter by resource type
        user_id: Filter by user ID
        page: Page number
        page_size: Items per page
        sort_by: Sort criteria
        order: Sort order
        current_user: Authenticated admin user
        db: Database session

    Returns:
        dict: Paginated audit logs
    """
    # Build base query
    query = db.query(AuditLog)

    # Apply filters
    if action:
        query = query.filter(AuditLog.action == action)
    if resource_type:
        query = query.filter(AuditLog.resource_type == resource_type)
    if user_id:
        query = query.filter(AuditLog.user_id == user_id)

    SORT_COLUMNS = {
        "date": AuditLog.created_at,
        "action": AuditLog.action,
        "resource_type": AuditLog.resource_type,
    }

    # Apply sorting
    sort_column = SORT_COLUMNS.get(sort_by, AuditLog.created_at)

    if order == "asc":
        query = query.order_by(asc(sort_column))
    else:
        query = query.order_by(desc(sort_column))

    # Get total count
    total = query.count()

    # Apply pagination
    offset = (page - 1) * page_size
    logs = query.offset(offset).limit(page_size).all()

    # Join with users to get user info
    logs_with_users = []
    for log in logs:
        user = db.query(User).filter(User.id == log.user_id).first()
        log_dict = {
            "id": log.id,
            "user_id": log.user_id,
            "action": log.action.value if hasattr(log.action, 'value') else str(log.action),
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "old_values": log.old_values,
            "new_values": log.new_values,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "created_at": log.created_at.isoformat() if log.created_at else None,
            "user": {
                "username": user.username if user else "Unknown",
                "full_name": user.full_name if user else "Unknown"
            } if user else None
        }
        logs_with_users.append(log_dict)

    # Calculate pagination metadata
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "items": logs_with_users,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_previous": page > 1
    }


@router.get("/{log_id}")
async def get_audit_log(
    log_id: int,
    current_user: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Get details of a specific audit log entry.

    Only accessible by admin users.

    Args:
        log_id: Audit log ID
        current_user: Authenticated admin user
        db: Database session

    Returns:
        AuditLog: Audit log entry
    """
    log = db.query(AuditLog).filter(AuditLog.id == log_id).first()

    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Audit log not found"
        )

    return log
