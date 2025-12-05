"""
Peachtree Bank API - Main Application Entry Point

This is a FastAPI application that manages bank transactions for the Peachtree Bank.
It provides authentication, transaction management, and status tracking.

Author: Pavel K.
Date: 2025
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import os

# Import routes and models
from app.routers import auth, transactions
from app.database import Base, engine, SessionLocal
from app.models import User, Transaction, UserRole
from app.core.config import settings
from app.core.security import hash_password
from app.core.rate_limit import limiter, RateLimitExceeded, _rate_limit_exceeded_handler
from slowapi.middleware import SlowAPIMiddleware

def ensure_default_users() -> None:
    """
    Initialize the database at startup of the server.

    - Ensures that the tables exist.
    - Migrate the schema if necessary.
    - Creates default users if they do not exist:
      * demo (user role)
      * admin (admin role)
      * viewer (viewer role)
    - In development environment, sets the initial test balance of 50 000 for the demo user.
    """
    # First, create all tables
    Base.metadata.create_all(bind=engine)

    # Then, migrate schema if needed (add missing columns)
    from app.core.migrations import migrate_database
    try:
        migrate_database()
    except Exception as e:
        print(f"Warning: Migration encountered an issue: {e}")
        print("Continuing anyway...")

    db = SessionLocal()
    try:
        # First, ensure all users have valid role values
        from sqlalchemy import text
        db.execute(text("""
            UPDATE users
            SET role = 'user'
            WHERE role IS NULL OR role NOT IN ('admin', 'user', 'viewer')
        """))
        db.commit()

        # Create or update demo user (user role)
        demo_user = db.query(User).filter(User.username == "demo").first()
        if not demo_user:
            demo_user = User(
                username="demo",
                email="demo@example.com",
                password_hash=hash_password("demo123"),
                full_name="Demo User",
                role=UserRole.USER.value
            )
            db.add(demo_user)
            db.commit()
            db.refresh(demo_user)
            print("✓ Created default demo user (username: demo, password: demo123)")
        else:
            if demo_user.role is None or demo_user.role == '':
                demo_user.role = UserRole.USER.value
                db.commit()
                db.refresh(demo_user)

        if settings.ENVIRONMENT == "development":
            demo_user.balance = 50000.0
            db.commit()
            db.refresh(demo_user)

        # Create or update admin user
        admin_user = db.query(User).filter(User.username == "admin").first()
        if not admin_user:
            admin_user = User(
                username="admin",
                email="admin@peachtreebank.com",
                password_hash=hash_password("admin123"),
                full_name="Administrator",
                role=UserRole.ADMIN.value,
                balance=100000.0  # Higher balance for admin
            )
            db.add(admin_user)
            db.commit()
            print("✓ Created default admin user (username: admin, password: admin123)")
        else:
            # Ensure existing admin user has admin role
            if admin_user.role != UserRole.ADMIN.value:
                admin_user.role = UserRole.ADMIN.value
                db.commit()
                print("✓ Updated existing admin user role")

        # Create or update viewer user
        viewer_user = db.query(User).filter(User.username == "viewer").first()
        if not viewer_user:
            viewer_user = User(
                username="viewer",
                email="viewer@peachtreebank.com",
                password_hash=hash_password("viewer123"),
                full_name="Viewer User",
                role=UserRole.VIEWER.value,
                balance=0.0  # Viewer has read-only access, no balance needed
            )
            db.add(viewer_user)
            db.commit()
            print("✓ Created default viewer user (username: viewer, password: viewer123)")
        else:
            # Ensure existing viewer user has viewer role
            if viewer_user.role != UserRole.VIEWER.value:
                viewer_user.role = UserRole.VIEWER.value
                db.commit()
                print("✓ Updated existing viewer user role")

    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context for FastAPI application.

    Replaces deprecated on_event startup hooks.
    """
    # Startup logic
    Base.metadata.create_all(bind=engine)
    ensure_default_users()
    yield
    # Shutdown logic (if needed) can go here


# Initialize FastAPI app with lifespan handler
app = FastAPI(
    title="Peachtree Bank API",
    description="API for managing bank transactions with status tracking",
    version="1.0.0",
    lifespan=lifespan,
)

# Add rate limiter to app state
app.state.limiter = limiter

# Add SlowAPI middleware for rate limiting (only in non-test environments)
# In test environment, this is disabled to avoid conflicts with TestClient
if not os.getenv("TESTING"):
    app.add_middleware(SlowAPIMiddleware)

# Handle rate limit exceeded errors
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Configure CORS - Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,  # React dev server: http://localhost:3000
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Include routers for different features
from app.routers import audit, admin

app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(transactions.router, prefix="/api/transactions", tags=["Transactions"])
app.include_router(audit.router, prefix="/api/audit", tags=["Audit"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])


@app.get("/api/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint to verify API is running.
    Useful for monitoring and deployment checks.

    Returns:
        dict: Status information
    """
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    }


@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint with API information.

    Returns:
        dict: API documentation and endpoints
    """
    return {
        "application": "Peachtree Bank API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "authentication": "/api/auth",
            "transactions": "/api/transactions",
            "health": "/api/health"
        }
    }


if __name__ == "__main__":
    import uvicorn
    # Run the application
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True  # Enable auto-reload during development
    )
