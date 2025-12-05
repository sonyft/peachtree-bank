"""
Transactions Router

This module handles transaction management endpoints:
- Create new transactions
- List transactions with filtering and sorting
- Get transaction details
- Update transaction status

Transactions have three states: SENT, RECEIVED, PAID
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.models import Transaction, User, TransactionStatus
from app.schemas import TransactionCreate, TransactionResponse, TransactionUpdate, PaginatedTransactionResponse
from app.core.dependencies import get_current_user
from app.core.rbac import require_permission, Permission
from app.core.audit import log_transaction_create, log_transaction_update
from app.core.rate_limit import RATE_LIMITS

router = APIRouter()


@router.post("/", response_model=TransactionResponse, status_code=status.HTTP_201_CREATED)
async def create_transaction(
    request: Request,
    transaction_data: TransactionCreate,
    current_user: User = Depends(require_permission(Permission.CREATE_TRANSACTION)),
    db: Session = Depends(get_db)
):
    """
    Create a new transaction.

    This endpoint creates a new transaction for the authenticated user.
    The transaction starts with SENT status.

    Args:
        transaction_data: Transaction details
        current_user: Authenticated user (from JWT token)
        db: Database session

    Returns:
        TransactionResponse: The created transaction

    Raises:
        HTTPException 400: If amount is invalid or insufficient balance
    """
    user = current_user

    # Validate amount
    if transaction_data.amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Amount must be greater than 0"
        )

    # Check for available balance - for testing purposes we simulate a real debit on the account
    if transaction_data.amount > user.balance:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient balance"
        )

    # Create transaction with SENT status
    new_transaction = Transaction(
        user_id=user.id,
        to_contractor=transaction_data.to_contractor,
        transaction_type=transaction_data.transaction_type,
        amount=-transaction_data.amount,  # Negative for outgoing transactions
        status=TransactionStatus.SENT
    )

    # Decrease the balance of the user by the size of the transfer
    user.balance -= transaction_data.amount

    # Save to database
    db.add(new_transaction)
    db.commit()
    db.refresh(new_transaction)

    # Log audit trail
    log_transaction_create(
        db=db,
        user=current_user,
        transaction_id=new_transaction.id,
        transaction_data={
            "to_contractor": new_transaction.to_contractor,
            "transaction_type": new_transaction.transaction_type,
            "amount": abs(new_transaction.amount),
            "status": new_transaction.status.value
        },
        request=request
    )

    return new_transaction


@router.get("/", response_model=PaginatedTransactionResponse)
async def list_transactions(
    request: Request,
    sort_by: str = Query("date", pattern="^(date|contractor|amount)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    search: Optional[str] = Query(None, description="Search by contractor name"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(require_permission(Permission.READ_TRANSACTION)),
    db: Session = Depends(get_db)
):
    """
    List transactions for the authenticated user with filtering, sorting, and pagination.

    This endpoint retrieves paginated transactions for the authenticated user
    with options to filter by contractor name and sort by date, contractor, or amount.

    Args:
        sort_by: Sort criteria (date, contractor, amount)
        order: Sort order (asc, desc)
        search: Optional search string for contractor name
        page: Page number (starts from 1)
        page_size: Number of items per page (1-100)
        current_user: Authenticated user (from JWT token)
        db: Database session

    Returns:
        dict: Paginated response with transactions, total count, page info
    """
    user = current_user

    # Build base query
    query = db.query(Transaction).filter(Transaction.user_id == user.id)

    # Apply search filter
    if search:
        query = query.filter(
            Transaction.to_contractor.ilike(f"%{search}%")
        )

    # Define the mapping once
    SORT_COLUMNS = {
        "date": Transaction.created_at,
        "contractor": Transaction.to_contractor,
        "amount": Transaction.amount,
    }

    # Apply sorting
    sort_column = SORT_COLUMNS.get(sort_by, Transaction.created_at)

    # Sort ascending or descending
    if order == "asc":
        query = query.order_by(asc(sort_column))
    else:
        query = query.order_by(desc(sort_column))

    # Get total count before pagination
    total = query.count()

    # Apply pagination
    offset = (page - 1) * page_size
    transactions = query.offset(offset).limit(page_size).all()

    # Calculate pagination metadata
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "items": transactions,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_previous": page > 1
    }


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get details of a specific transaction.

    Args:
        transaction_id: ID of the transaction
        current_user: Authenticated user (from JWT token)
        db: Database session

    Returns:
        TransactionResponse: The transaction details

    Raises:
        HTTPException 404: If transaction not found or user doesn't own it
    """
    # Query transaction and verify user owns it
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id
    ).first()

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    return transaction


@router.patch("/{transaction_id}", response_model=TransactionResponse)
async def update_transaction_status(
    request: Request,
    transaction_id: int,
    status_update: TransactionUpdate,
    current_user: User = Depends(require_permission(Permission.UPDATE_TRANSACTION)),
    db: Session = Depends(get_db)
):
    """
    Update the status of a transaction.

    This endpoint allows changing the status of a transaction
    through the state flow: SENT -> RECEIVED -> PAID

    Args:
        transaction_id: ID of the transaction
        status_update: New status
        current_user: Authenticated user (from JWT token)
        db: Database session

    Returns:
        TransactionResponse: The updated transaction

    Raises:
        HTTPException 404: If transaction not found or user doesn't own it
        HTTPException 400: If status update is invalid
    """
    # Query transaction and verify user owns it
    transaction = db.query(Transaction).filter(
        Transaction.id == transaction_id,
        Transaction.user_id == current_user.id
    ).first()

    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )

    # Validate status transition (optional: enforce state machine)
    valid_statuses = [TransactionStatus.SENT, TransactionStatus.RECEIVED, TransactionStatus.PAID]
    if status_update.status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status"
        )

    # Store old values for audit log
    old_values = {
        "status": transaction.status.value,
        "updated_at": transaction.updated_at.isoformat() if transaction.updated_at else None
    }

    # Update transaction
    transaction.status = status_update.status
    transaction.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(transaction)

    # Log audit trail
    log_transaction_update(
        db=db,
        user=current_user,
        transaction_id=transaction.id,
        old_values=old_values,
        new_values={
            "status": transaction.status.value,
            "updated_at": transaction.updated_at.isoformat()
        },
        request=request
    )

    return transaction
