"""
Database Configuration and Session Management

This module sets up SQLAlchemy ORM for database operations.
It provides the database engine and session management.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

# Create database engine
# - For SQLite we use the special flag check_same_thread
# - For PostgreSQL (and others) we do not pass connect_args
if settings.DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False},
    )
else:
    engine = create_engine(settings.DATABASE_URL)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create base class for all models
Base = declarative_base()


def get_db():
    """
    Dependency injection function to get database session.
    Used in FastAPI dependency injection.

    Yields:
        Session: Database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
