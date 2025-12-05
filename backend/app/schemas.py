"""
Pydantic Schemas for Request/Response Validation

This module defines Pydantic models for validating API requests and responses.
It ensures type safety and automatic OpenAPI documentation.
"""

from __future__ import annotations
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from typing import Optional, List
from enum import Enum
from datetime import datetime


class TransactionStatus(str, Enum):
    """Transaction status enum for schema validation"""
    SENT = "sent"
    RECEIVED = "received"
    PAID = "paid"


# ==================== Authentication Schemas ====================

class UserRegisterRequest(BaseModel):
    """
    Schema for user registration request.

    Attributes:
        username: Unique username (3-50 characters)
        email: Valid email address
        password: Password (minimum 6 characters recommended)
        full_name: User's full name
    """
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)
    full_name: str = Field(..., min_length=1, max_length=100)


class UserLoginRequest(BaseModel):
    """
    Schema for user login request.

    Attributes:
        username: Username for authentication
        password: Password for authentication
    """
    username: str
    password: str


class UserResponse(BaseModel):
    """
    Schema for user response (safe data, no passwords).

    Attributes:
        id: User ID
        username: Username
        email: Email address
        full_name: Full name
        from_account: User's account identifier
        balance: Current balance
        role: User role (admin, user, viewer)
        created_at: Account creation timestamp
    """
    id: int
    username: str
    email: str
    full_name: str
    from_account: str
    balance: float
    role: str
    created_at: datetime

    # Pydantic v2 config
    model_config = ConfigDict(from_attributes=True)


class UserDetailResponse(UserResponse):
    """
    Extended user response with transactions list.

    Attributes:
        transactions: List of user's transactions
    """
    transactions: List["TransactionResponse"] = []


class TokenResponse(BaseModel):
    """
    Schema for authentication token response.

    Attributes:
        access_token: JWT access token
        token_type: Type of token (always "bearer")
        user: Basic user information
    """
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# ==================== Transaction Schemas ====================

class TransactionCreate(BaseModel):
    """
    Schema for creating a new transaction.

    Attributes:
        to_contractor: Name of beneficiary/contractor
        transaction_type: Type of transaction
        amount: Transaction amount (positive number)
    """
    to_contractor: str = Field(..., min_length=1, max_length=100)
    transaction_type: str = Field(default="Online Transfer", max_length=50)
    amount: float = Field(..., gt=0)


class TransactionUpdate(BaseModel):
    """
    Schema for updating transaction status.

    Attributes:
        status: New transaction status
    """
    status: TransactionStatus


class TransactionResponse(BaseModel):
    """
    Schema for transaction response.

    Attributes:
        id: Transaction ID
        user_id: User ID who owns the transaction
        to_contractor: Beneficiary name
        transaction_type: Type of transaction
        amount: Transaction amount
        status: Current status
        created_at: Creation timestamp
        updated_at: Last update timestamp
    """
    id: int
    user_id: int
    to_contractor: str
    transaction_type: str
    amount: float
    status: TransactionStatus
    created_at: datetime
    updated_at: datetime

    # Pydantic v2 config
    model_config = ConfigDict(from_attributes=True)


# ==================== User Schemas ====================
# Note: UserResponse and UserDetailResponse are already defined above, this section is for additional user-related schemas


# ==================== Pagination Schemas ====================

class PaginatedResponse(BaseModel):
    """
    Generic paginated response schema.

    Attributes:
        items: List of items for current page
        total: Total number of items
        page: Current page number
        page_size: Number of items per page
        total_pages: Total number of pages
        has_next: Whether there is a next page
        has_previous: Whether there is a previous page
    """
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_previous: bool


class PaginatedTransactionResponse(PaginatedResponse):
    """Paginated response for transactions."""
    items: List[TransactionResponse]


# ==================== Audit Log Schemas ====================

class AuditLogResponse(BaseModel):
    """Schema for audit log response."""
    id: int
    user_id: int
    action: str
    resource_type: str
    resource_id: Optional[int]
    old_values: Optional[str]  # JSON string
    new_values: Optional[str]  # JSON string
    ip_address: Optional[str]
    user_agent: Optional[str]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PaginatedAuditLogResponse(PaginatedResponse):
    """Paginated response for audit logs."""
    items: List[AuditLogResponse]


class PaginatedUserResponse(PaginatedResponse):
    """Paginated response for users."""
    items: List[UserResponse]


class UserRoleUpdate(BaseModel):
    """Schema for updating user role."""
    role: str = Field(..., pattern="^(admin|user|viewer)$")
