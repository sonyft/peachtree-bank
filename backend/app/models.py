"""
SQLAlchemy ORM Models

This module defines the database models for the Peachtree Bank application.
Models include User and Transaction with their relationships.
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Enum, ForeignKey, Text, Table
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import enum


class TransactionStatus(str, enum.Enum):
    """
    Enum for transaction status.

    Status flow:
    - SENT: Transaction has been sent to beneficiary
    - RECEIVED: Beneficiary has received the transaction
    - PAID: Payment has been processed/completed
    """
    SENT = "sent"
    RECEIVED = "received"
    PAID = "paid"


class UserRole(str, enum.Enum):
    """
    Enum for user roles.

    Roles:
    - ADMIN: Full access to all features
    - USER: Standard user with transaction management
    - VIEWER: Read-only access
    """
    ADMIN = "admin"
    USER = "user"
    VIEWER = "viewer"


class AuditAction(str, enum.Enum):
    """
    Enum for audit log actions.
    """
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    LOGIN = "login"
    LOGOUT = "logout"
    VIEW = "view"


class User(Base):
    """
    User model for storing user account information.

    Attributes:
        id: Unique user identifier (primary key)
        username: Unique username for login
        email: User email address
        password_hash: Hashed password for security
        full_name: User's full name
        from_account: User's account identifier (e.g., "Free Checking(4692)")
        balance: Current account balance
        created_at: Account creation timestamp
        transactions: Relationship to user's transactions
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100))
    from_account = Column(String(50), default="Free Checking(4692)")
    balance = Column(Float, default=5824.76)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Role field - use String instead of Enum for better compatibility with existing data
    role = Column(String(20), default=UserRole.USER.value, nullable=False)

    # Relationship to transactions
    transactions = relationship("Transaction", back_populates="user", cascade="all, delete-orphan")

    # Relationship to audit logs
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.username}>"


class Transaction(Base):
    """
    Transaction model for storing transaction records.

    Attributes:
        id: Unique transaction identifier (primary key)
        user_id: Foreign key to User
        to_contractor: Name of the contractor/beneficiary
        transaction_type: Type of transaction (e.g., "Card Payment", "Online Transfer")
        amount: Transaction amount
        status: Current transaction status (SENT, RECEIVED, PAID)
        created_at: Transaction creation timestamp
        updated_at: Last update timestamp
        user: Relationship to User
    """
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    to_contractor = Column(String(100), nullable=False)
    transaction_type = Column(String(50), default="Online Transfer")
    amount = Column(Float, nullable=False)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.SENT)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to user
    user = relationship("User", back_populates="transactions")

    def __repr__(self):
        return f"<Transaction {self.id} - {self.to_contractor}: {self.amount}>"


class AuditLog(Base):
    """
    Audit log model for tracking all changes in the system.

    Attributes:
        id: Unique audit log identifier (primary key)
        user_id: Foreign key to User who performed the action
        action: Type of action (CREATE, UPDATE, DELETE, LOGIN, etc.)
        resource_type: Type of resource (Transaction, User, etc.)
        resource_id: ID of the affected resource
        old_values: JSON string of old values (before change)
        new_values: JSON string of new values (after change)
        ip_address: IP address of the user
        user_agent: User agent string
        created_at: Timestamp when the action occurred
        user: Relationship to User
    """
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    action = Column(Enum(AuditAction), nullable=False, index=True)
    resource_type = Column(String(50), nullable=False, index=True)
    resource_id = Column(Integer, nullable=True, index=True)
    old_values = Column(Text, nullable=True)  # JSON string
    new_values = Column(Text, nullable=True)  # JSON string
    ip_address = Column(String(45), nullable=True)  # IPv6 compatible
    user_agent = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # Relationship to user
    user = relationship("User", back_populates="audit_logs")

    def __repr__(self):
        return f"<AuditLog {self.id} - {self.action} on {self.resource_type}:{self.resource_id}>"
