"""
Rate Limiting Middleware

This module provides rate limiting functionality to protect API endpoints
from abuse and DoS attacks.
"""

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi import status

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)


def get_rate_limit_key(request: Request) -> str:
    """
    Get rate limit key based on user ID if authenticated, otherwise IP.

    Args:
        request: FastAPI request object

    Returns:
        str: Rate limit key
    """
    # Try to get user ID from request state (set by auth middleware)
    user_id = getattr(request.state, "user_id", None)
    if user_id:
        return f"user:{user_id}"

    # Fallback to IP address
    return get_remote_address(request)


# Rate limit configurations
RATE_LIMITS = {
    "default": "100/minute",
    "auth": "10/minute",  # Stricter for auth endpoints
    "transaction_create": "30/minute",  # Transaction creation
    "transaction_update": "60/minute",  # Transaction updates
    "admin": "200/minute",  # Higher limit for admins
}


def apply_rate_limit(limit: str = "default"):
    """
    Decorator factory for applying rate limits to endpoints.

    Args:
        limit: Rate limit string (e.g., "100/minute")

    Returns:
        Decorator function
    """
    def decorator(func):
        return limiter.limit(limit)(func)
    return decorator
