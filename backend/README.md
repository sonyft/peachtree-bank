# Peachtree Bank API

Python FastAPI backend for the Peachtree Bank transaction management application.

## Overview

This API provides:
- User authentication (registration, login)
- Transaction management (create, list, filter, sort)
- Transaction status tracking (SENT, RECEIVED, PAID)
- RESTful endpoints with automatic OpenAPI documentation

## Technology Stack

- **Framework**: FastAPI (modern, fast Python web framework)
- **Database**: SQLAlchemy ORM with SQLite (development) / PostgreSQL (production)
- **Authentication**: JWT tokens with bcrypt password hashing
- **Validation**: Pydantic for request/response validation

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup

1. Create virtual environment:
```bash
python3 -m venv .venv

source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure environment:
```bash
cp .env.example .env
# Edit .env with your configuration
```

4. Initialize database:
```bash
# Database will be created automatically on first run
```

## Running the Application

### Development
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

### Production
```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## API Documentation

### Auto-generated Documentation
- **Swagger UI**: http://localhost:8000/docs

### Key Endpoints

#### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login and get JWT token
- `POST /api/auth/reset-balance` - Reset balance only for demo account (testing)
- `GET /api/auth/verify` - Verify token

#### Transactions
- `POST /api/transactions/` - Create transaction
- `GET /api/transactions/` - List transactions (with filtering and sorting)
- `GET /api/transactions/{id}` - Get transaction details
- `PATCH /api/transactions/{id}` - Update transaction status

#### Audit
- `GET /api/audit/` - List Audit Logs
- `GET /api/audit/{log_id}` - Get Audit Log

#### Admin
- `GET /api/admin/users` - List all Users
- `POST /api/admin/users` - Create user
- `PATCH /api/admin/users/{user_id}/role` - Update User role
- `GET /api/admin/users\{user_id}` - Get User


## Project Structure

```
backend/
├── app/
│   ├── core/
│   │   ├── config.py           # Configuration settings
│   │   ├── security.py         # JWT and password utilities
│   ├── routers/
│   │   ├── auth.py             # Authentication endpoints
│   │   ├── transactions.py     # Transaction endpoints
│   ├── models.py               # SQLAlchemy models
│   ├── schemas.py              # Pydantic validation schemas
│   ├── database.py             # Database setup
│   ├── main.py                 # Application entry point
├── requirements.txt            # Python dependencies
├── .env.example                # Environment template
└── README.md                   # This file
```

## Database Models

### User
- id, username, email, password_hash, full_name, from_account, balance, created_at
- Relationships: transactions (one-to-many)

### Transaction
- id, user_id, to_contractor, transaction_type, amount, status, created_at, updated_at
- Status enum: SENT, RECEIVED, PAID
- Relationships: user (many-to-one)

### Audit Logs
- id, user_id, action, resource_type, resource_id, old_values, new_values, ip_address, user_agent, created_at
- Relationships: user (many-to-one), resource_id (many-to-one)

## Security Considerations

1. **JWT Tokens**: Each API call requires authentication token
2. **Password Hashing**: Passwords are hashed with bcrypt
3. **Input Validation**: All inputs validated with Pydantic
4. **CORS**: Configured to only allow frontend origin
5. **SQL Injection Prevention**: Using SQLAlchemy ORM

### Production Checklist
- [ ] Change SECRET_KEY in .env
- [ ] Use PostgreSQL database
- [ ] Enable HTTPS
- [ ] Set secure CORS origins
- [ ] Use environment variables for sensitive data
- [ ] Add rate limiting
- [ ] Enable logging and monitoring

## Development

### Running Tests
```bash
pytest
```

## Design Decisions

1. **FastAPI**: Chosen for automatic documentation, type safety, and performance
2. **SQLAlchemy ORM**: Provides database abstraction and easy migrations
3. **JWT Authentication**: Stateless, scalable authentication method
4. **SQLite default**: Easy setup for development, PostgreSQL for production
5. **Pydantic schemas**: Type validation and automatic OpenAPI docs

## Future Enhancements

- [ ] Role-based access control (RBAC)
- [ ] Transaction pagination
- [ ] Export transactions (CSV, PDF)
- [ ] Advanced filtering and analytics
- [ ] Two-factor authentication
- [ ] WebSocket for real-time updates

## License

Pavel Kanchev
