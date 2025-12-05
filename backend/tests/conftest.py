"""
Pytest configuration and fixtures for testing.

This module provides shared fixtures for database setup,
test client, and test data.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import User, Transaction, TransactionStatus
from app.core.security import hash_password, create_access_token
from datetime import timedelta


# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session():
    """
    Create a fresh database session for each test.
    Tables are created and dropped for each test.
    """
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session):
    """
    Create a test client with database dependency override.
    """
    import os
    os.environ["TESTING"] = "1"  # Disable rate limiting middleware in tests

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    os.environ.pop("TESTING", None)


@pytest.fixture
def test_user(db_session):
    """
    Create a test user for testing.
    """
    user = User(
        username="testuser",
        email="test@example.com",
        password_hash=hash_password("testpass123"),
        full_name="Test User",
        balance=1000.0
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def demo_user(db_session):
    """
    Create a demo user for testing.
    """
    user = User(
        username="demo",
        email="demo@example.com",
        password_hash=hash_password("demo123"),
        full_name="Demo User",
        balance=5000.0
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_transaction(db_session, test_user):
    """
    Create a test transaction for testing.
    """
    transaction = Transaction(
        user_id=test_user.id,
        to_contractor="Test Contractor",
        transaction_type="Online Transfer",
        amount=-100.0,
        status=TransactionStatus.SENT
    )
    db_session.add(transaction)
    db_session.commit()
    db_session.refresh(transaction)
    return transaction


@pytest.fixture
def auth_headers(test_user):
    """
    Create authentication headers with JWT token for test_user.
    """
    token = create_access_token(
        data={"sub": test_user.username, "user_id": test_user.id},
        expires_delta=timedelta(minutes=30)
    )
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def demo_auth_headers(demo_user):
    """
    Create authentication headers with JWT token for demo_user.
    """
    token = create_access_token(
        data={"sub": demo_user.username, "user_id": demo_user.id},
        expires_delta=timedelta(minutes=30)
    )
    return {"Authorization": f"Bearer {token}"}
