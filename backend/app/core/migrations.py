"""
Database Migration Utilities

This module provides utilities for migrating database schema
when new columns or tables are added to models.
"""

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from app.database import engine
from app.models import User, AuditLog, UserRole
from app.core.config import settings


def migrate_database() -> None:
    """
    Migrate database schema to match current models.
    This function adds missing columns and tables.
    """
    inspector = inspect(engine)

    # Check if users table exists
    if "users" in inspector.get_table_names():
        # Get existing columns
        existing_columns = [col["name"] for col in inspector.get_columns("users")]

        # Add role column if it doesn't exist
        if "role" not in existing_columns:
            print("Adding 'role' column to users table...")
            with engine.connect() as conn:
                if settings.DATABASE_URL.startswith("sqlite"):
                    # SQLite - add column with default value
                    # Note: SQLite doesn't support NOT NULL with DEFAULT in ALTER TABLE
                    # So we add it as nullable first, then update and make it NOT NULL
                    conn.execute(text("""
                        ALTER TABLE users
                        ADD COLUMN role VARCHAR(20)
                    """))
                    conn.commit()

                    # Update existing users to have default role
                    conn.execute(text("""
                        UPDATE users
                        SET role = 'user'
                        WHERE role IS NULL
                    """))
                    conn.commit()
                else:
                    # PostgreSQL - can add with DEFAULT and NOT NULL
                    conn.execute(text("""
                        ALTER TABLE users
                        ADD COLUMN role VARCHAR(20) DEFAULT 'user' NOT NULL
                    """))
                    conn.commit()

            print("✓ Added 'role' column to users table")

    # Ensure audit_logs table exists
    if "audit_logs" not in inspector.get_table_names():
        print("Creating audit_logs table...")
        AuditLog.__table__.create(bind=engine, checkfirst=True)
        print("✓ Created audit_logs table")

    print("Database migration completed successfully!")
