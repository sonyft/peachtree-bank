"""
Tests for transaction endpoints.

Tests cover:
- Create transaction
- List transactions
- Get transaction details
- Update transaction status
- Balance deduction
"""

import pytest
from fastapi import status
from app.models import TransactionStatus


class TestCreateTransaction:
    """Tests for create transaction endpoint."""

    def test_create_transaction_success(self, client, test_user, db_session, auth_headers):
        """Test successful transaction creation."""
        initial_balance = test_user.balance

        response = client.post(
            "/api/transactions/",
            json={
                "to_contractor": "Amazon Online Store",
                "transaction_type": "Online Transfer",
                "amount": 100.0
            },
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_201_CREATED
        data = response.json()
        assert data["to_contractor"] == "Amazon Online Store"
        assert data["transaction_type"] == "Online Transfer"
        assert data["amount"] == -100.0  # Negative for outgoing
        assert data["status"] == "sent"
        assert data["user_id"] == test_user.id

        # Verify balance was deducted
        db_session.refresh(test_user)
        assert test_user.balance == initial_balance - 100.0

    def test_create_transaction_insufficient_balance(self, client, test_user, db_session, auth_headers):
        """Test transaction creation with insufficient balance."""
        # Set user balance to low amount
        test_user.balance = 50.0
        db_session.commit()
        db_session.refresh(test_user)

        response = client.post(
            "/api/transactions/",
            json={
                "to_contractor": "Amazon Online Store",
                "transaction_type": "Online Transfer",
                "amount": 200.0  # More than balance
            },
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert "Insufficient balance" in response.json()["detail"]

    def test_create_transaction_invalid_amount(self, client, test_user, auth_headers):
        """Test transaction creation with invalid amount."""
        response = client.post(
            "/api/transactions/",
            json={
                "to_contractor": "Amazon Online Store",
                "transaction_type": "Online Transfer",
                "amount": -50.0  # Negative amount
            },
            headers=auth_headers
        )
        # Pydantic validation happens before endpoint logic, returns 422
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_transaction_zero_amount(self, client, test_user, auth_headers):
        """Test transaction creation with zero amount."""
        response = client.post(
            "/api/transactions/",
            json={
                "to_contractor": "Amazon Online Store",
                "transaction_type": "Online Transfer",
                "amount": 0.0
            },
            headers=auth_headers
        )
        # Pydantic validation happens before endpoint logic, returns 422
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_create_transaction_unauthorized(self, client):
        """Test transaction creation without authentication."""
        response = client.post(
            "/api/transactions/",
            json={
                "to_contractor": "Amazon Online Store",
                "transaction_type": "Online Transfer",
                "amount": 100.0
            }
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestListTransactions:
    """Tests for list transactions endpoint."""

    def test_list_transactions_success(self, client, test_user, test_transaction, auth_headers):
        """Test successful transaction listing."""
        response = client.get(
            "/api/transactions/",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, dict)
        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert isinstance(data["items"], list)
        assert len(data["items"]) >= 1
        assert any(t["id"] == test_transaction.id for t in data["items"])

    def test_list_transactions_with_sorting(self, client, test_user, db_session, auth_headers):
        """Test transaction listing with sorting."""
        # Create multiple transactions
        from app.models import Transaction
        for i in range(3):
            trans = Transaction(
                user_id=test_user.id,
                to_contractor=f"Contractor {i}",
                transaction_type="Online Transfer",
                amount=-(10.0 * (i + 1)),
                status=TransactionStatus.SENT
            )
            db_session.add(trans)
        db_session.commit()

        # Test sorting by amount descending
        response = client.get(
            "/api/transactions/?sort_by=amount&order=desc",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, dict)
        assert "items" in data
        # Check sorting
        items = data["items"]
        if len(items) > 1:
            amounts = [t["amount"] for t in items]
            assert amounts == sorted(amounts, reverse=True)

    def test_list_transactions_with_search(self, client, test_user, test_transaction, auth_headers):
        """Test transaction listing with search filter."""
        response = client.get(
            "/api/transactions/?search=Test",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, dict)
        assert "items" in data
        if len(data["items"]) > 0:
            assert all("Test" in t["to_contractor"] for t in data["items"])

    def test_list_transactions_unauthorized(self, client):
        """Test listing transactions without authentication."""
        response = client.get(
            "/api/transactions/"
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN


class TestGetTransaction:
    """Tests for get transaction endpoint."""

    def test_get_transaction_success(self, client, test_user, test_transaction, auth_headers):
        """Test successful transaction retrieval."""
        response = client.get(
            f"/api/transactions/{test_transaction.id}",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == test_transaction.id
        assert data["to_contractor"] == test_transaction.to_contractor
        assert data["amount"] == test_transaction.amount

    def test_get_transaction_not_found(self, client, test_user, auth_headers):
        """Test getting non-existent transaction."""
        response = client.get(
            "/api/transactions/99999",
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Transaction not found" in response.json()["detail"]

    def test_get_transaction_wrong_user(self, client, test_user, db_session):
        """Test getting transaction that belongs to different user."""
        # Create another user
        from app.models import User
        from app.core.security import hash_password
        other_user = User(
            username="otheruser",
            email="other@example.com",
            password_hash=hash_password("pass123"),
            full_name="Other User"
        )
        db_session.add(other_user)
        db_session.commit()
        db_session.refresh(other_user)

        # Create transaction for other user
        from app.models import Transaction
        other_transaction = Transaction(
            user_id=other_user.id,
            to_contractor="Other Contractor",
            transaction_type="Online Transfer",
            amount=-50.0,
            status=TransactionStatus.SENT
        )
        db_session.add(other_transaction)
        db_session.commit()
        db_session.refresh(other_transaction)

        # Try to get it with test_user's token (should fail - different user)
        from app.core.security import create_access_token
        from datetime import timedelta
        test_token = create_access_token(
            data={"sub": test_user.username, "user_id": test_user.id},
            expires_delta=timedelta(minutes=30)
        )
        response = client.get(
            f"/api/transactions/{other_transaction.id}",
            headers={"Authorization": f"Bearer {test_token}"}
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestUpdateTransactionStatus:
    """Tests for update transaction status endpoint."""

    def test_update_transaction_status_success(self, client, test_user, test_transaction, auth_headers):
        """Test successful transaction status update."""
        response = client.patch(
            f"/api/transactions/{test_transaction.id}",
            json={"status": "received"},
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "received"
        assert data["id"] == test_transaction.id

    def test_update_transaction_status_all_statuses(self, client, test_user, test_transaction, auth_headers):
        """Test updating transaction to all valid statuses."""
        statuses = ["sent", "received", "paid"]
        for new_status in statuses:
            response = client.patch(
                f"/api/transactions/{test_transaction.id}",
                json={"status": new_status},
                headers=auth_headers
            )
            assert response.status_code == status.HTTP_200_OK
            assert response.json()["status"] == new_status

    def test_update_transaction_status_invalid(self, client, test_user, test_transaction, auth_headers):
        """Test updating transaction with invalid status."""
        response = client.patch(
            f"/api/transactions/{test_transaction.id}",
            json={"status": "invalid_status"},
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    def test_update_transaction_not_found(self, client, test_user, auth_headers):
        """Test updating non-existent transaction."""
        response = client.patch(
            "/api/transactions/99999",
            json={"status": "received"},
            headers=auth_headers
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Transaction not found" in response.json()["detail"]
