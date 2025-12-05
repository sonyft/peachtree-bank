"""
Tests for authentication endpoints.

Tests cover:
- User registration
- User login
- Reset balance (dev only)
"""

import pytest
from fastapi import status
from app.core.config import settings


class TestUserRegistration:
    """Tests for user registration endpoint."""

    def test_register_success(self, client):
        """Test successful user registration."""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "newuser",
                "email": "newuser@example.com",
                "password": "password123",
                "full_name": "New User"
            }
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["username"] == "newuser"
        assert data["email"] == "newuser@example.com"
        assert data["full_name"] == "New User"
        assert "password" not in data
        assert "password_hash" not in data
        assert data["balance"] == 5824.76  # Default balance

    def test_register_duplicate_username(self, client, test_user):
        """Test registration with duplicate username."""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "testuser",  # Already exists
                "email": "different@example.com",
                "password": "password123",
                "full_name": "Different User"
            }
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Username already registered" in response.json()["detail"]

    def test_register_duplicate_email(self, client, test_user):
        """Test registration with duplicate email."""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "differentuser",
                "email": "test@example.com",  # Already exists
                "password": "password123",
                "full_name": "Different User"
            }
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Email already registered" in response.json()["detail"]

    def test_register_invalid_data(self, client):
        """Test registration with invalid data."""
        response = client.post(
            "/api/auth/register",
            json={
                "username": "ab",  # Too short
                "email": "invalid-email",  # Invalid email
                "password": "123",  # Too short
                "full_name": ""
            }
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestUserLogin:
    """Tests for user login endpoint."""

    def test_login_success(self, client, test_user):
        """Test successful login."""
        response = client.post(
            "/api/auth/login",
            json={
                "username": "testuser",
                "password": "testpass123"
            }
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert data["user"]["username"] == "testuser"
        assert data["user"]["id"] == test_user.id

    def test_login_invalid_username(self, client):
        """Test login with invalid username."""
        response = client.post(
            "/api/auth/login",
            json={
                "username": "nonexistent",
                "password": "password123"
            }
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Invalid username or password" in response.json()["detail"]

    def test_login_invalid_password(self, client, test_user):
        """Test login with invalid password."""
        response = client.post(
            "/api/auth/login",
            json={
                "username": "testuser",
                "password": "wrongpassword"
            }
        )
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert "Invalid username or password" in response.json()["detail"]

    def test_login_demo_user_resets_balance_in_dev(self, client, demo_user, db_session):
        """Test that demo user balance is reset to 50000 in development."""
        # Set environment to development for this test
        original_env = settings.ENVIRONMENT
        settings.ENVIRONMENT = "development"

        try:
            # Set initial balance to something different
            demo_user.balance = 1000.0
            db_session.commit()
            db_session.refresh(demo_user)

            response = client.post(
                "/api/auth/login",
                json={
                    "username": "demo",
                    "password": "demo123"
                }
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            # In dev, demo user balance should be reset to 50000
            assert data["user"]["balance"] == 50000.0
        finally:
            settings.ENVIRONMENT = original_env


class TestResetBalance:
    """Tests for reset balance endpoint (dev only)."""

    def test_reset_balance_demo_user_success(self, client, demo_user, db_session, demo_auth_headers):
        """Test reset balance for demo user in development."""
        original_env = settings.ENVIRONMENT
        settings.ENVIRONMENT = "development"

        try:
            # Set balance to something different
            demo_user.balance = 1000.0
            db_session.commit()
            db_session.refresh(demo_user)

            response = client.post(
                "/api/auth/reset-balance",
                headers=demo_auth_headers
            )
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["balance"] == 50000.0
            assert data["username"] == "demo"
        finally:
            settings.ENVIRONMENT = original_env

    def test_reset_balance_non_demo_user_forbidden(self, client, test_user, auth_headers):
        """Test reset balance for non-demo user returns 403."""
        original_env = settings.ENVIRONMENT
        settings.ENVIRONMENT = "development"

        try:
            response = client.post(
                "/api/auth/reset-balance",
                headers=auth_headers
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN
            assert "Only demo user can reset balance" in response.json()["detail"]
        finally:
            settings.ENVIRONMENT = original_env

    def test_reset_balance_not_available_in_production(self, client, demo_user, demo_auth_headers):
        """Test reset balance is not available in production."""
        original_env = settings.ENVIRONMENT
        settings.ENVIRONMENT = "production"

        try:
            response = client.post(
                "/api/auth/reset-balance",
                headers=demo_auth_headers
            )
            assert response.status_code == status.HTTP_404_NOT_FOUND
            assert "Not available in this environment" in response.json()["detail"]
        finally:
            settings.ENVIRONMENT = original_env

    def test_reset_balance_unauthorized(self, client):
        """Test reset balance without authentication."""
        original_env = settings.ENVIRONMENT
        settings.ENVIRONMENT = "development"

        try:
            response = client.post(
                "/api/auth/reset-balance"
            )
            assert response.status_code == status.HTTP_403_FORBIDDEN
        finally:
            settings.ENVIRONMENT = original_env
