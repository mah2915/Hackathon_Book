"""
Rate Limiting Middleware
Provides rate limiting for API endpoints, especially authentication routes.
"""

import time
from collections import defaultdict
from typing import Callable
from dataclasses import dataclass, field

from fastapi import Request, status
from fastapi.responses import JSONResponse

from src.config.settings import settings
from src.config.logging import get_logger

logger = get_logger(__name__)


@dataclass
class RateLimitEntry:
    """Track rate limit state for a single key."""
    tokens: float = field(default_factory=lambda: float(settings.rate_limit_requests))
    last_update: float = field(default_factory=time.time)


class TokenBucketRateLimiter:
    """
    Token bucket rate limiter implementation.

    Allows burst traffic while maintaining average rate limits.
    """

    def __init__(
        self,
        max_requests: int | None = None,
        period_seconds: int | None = None,
    ):
        """
        Initialize rate limiter.

        Args:
            max_requests: Maximum requests in the period
            period_seconds: Time period in seconds
        """
        self.max_requests = max_requests or settings.rate_limit_requests
        self.period = period_seconds or settings.rate_limit_period
        self.rate = self.max_requests / self.period  # tokens per second
        self.buckets: dict[str, RateLimitEntry] = defaultdict(RateLimitEntry)

    def _get_key(self, request: Request) -> str:
        """
        Get rate limit key for the request.

        Uses client IP, falling back to forwarded headers for proxies.
        """
        # Check for forwarded IP (behind proxy)
        forwarded = request.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()

        # Check for real IP header
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip

        # Fall back to client host
        if request.client:
            return request.client.host

        return "unknown"

    def is_allowed(self, request: Request) -> tuple[bool, dict]:
        """
        Check if request is allowed under rate limit.

        Args:
            request: FastAPI request

        Returns:
            Tuple of (is_allowed, rate_limit_info)
        """
        key = self._get_key(request)
        now = time.time()

        entry = self.buckets[key]

        # Add tokens based on time passed
        time_passed = now - entry.last_update
        entry.tokens = min(
            self.max_requests,
            entry.tokens + time_passed * self.rate
        )
        entry.last_update = now

        # Check if request is allowed
        if entry.tokens >= 1:
            entry.tokens -= 1
            allowed = True
        else:
            allowed = False

        # Calculate headers
        info = {
            "X-RateLimit-Limit": str(self.max_requests),
            "X-RateLimit-Remaining": str(max(0, int(entry.tokens))),
            "X-RateLimit-Reset": str(int(now + (1 - entry.tokens) / self.rate)),
        }

        if not allowed:
            retry_after = (1 - entry.tokens) / self.rate
            info["Retry-After"] = str(int(retry_after) + 1)

            logger.warning(
                f"Rate limit exceeded for {key}",
                extra={
                    "extra_fields": {
                        "client_ip": key,
                        "path": request.url.path,
                        "tokens_remaining": entry.tokens,
                    }
                },
            )

        return allowed, info

    def cleanup_old_entries(self, max_age_seconds: int = 3600) -> int:
        """
        Remove old entries to prevent memory growth.

        Args:
            max_age_seconds: Remove entries older than this

        Returns:
            Number of entries removed
        """
        now = time.time()
        cutoff = now - max_age_seconds

        old_keys = [
            key for key, entry in self.buckets.items()
            if entry.last_update < cutoff
        ]

        for key in old_keys:
            del self.buckets[key]

        return len(old_keys)


# Global rate limiters
default_limiter = TokenBucketRateLimiter()
auth_limiter = TokenBucketRateLimiter(max_requests=20, period_seconds=60)  # Stricter for auth


class RateLimitMiddleware:
    """
    Rate limiting middleware for FastAPI.

    Applies different limits based on endpoint paths.
    """

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)
        path = request.url.path

        # Select appropriate limiter
        if path.startswith("/auth"):
            limiter = auth_limiter
        else:
            limiter = default_limiter

        allowed, headers = limiter.is_allowed(request)

        if not allowed:
            response = JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "error": True,
                    "status_code": 429,
                    "message": "Rate limit exceeded. Please try again later.",
                },
                headers=headers,
            )
            await response(scope, receive, send)
            return

        # Add rate limit headers to response
        async def send_with_headers(message):
            if message["type"] == "http.response.start":
                response_headers = list(message.get("headers", []))
                for key, value in headers.items():
                    response_headers.append((key.encode(), value.encode()))
                message["headers"] = response_headers
            await send(message)

        await self.app(scope, receive, send_with_headers)


def rate_limit(
    max_requests: int | None = None,
    period_seconds: int | None = None,
) -> Callable:
    """
    Decorator for rate limiting specific endpoints.

    Args:
        max_requests: Maximum requests allowed
        period_seconds: Time period in seconds

    Example:
        @router.post("/expensive-operation")
        @rate_limit(max_requests=5, period_seconds=60)
        async def expensive_operation():
            ...
    """
    limiter = TokenBucketRateLimiter(max_requests, period_seconds)

    def decorator(func: Callable) -> Callable:
        async def wrapper(request: Request, *args, **kwargs):
            allowed, headers = limiter.is_allowed(request)

            if not allowed:
                return JSONResponse(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    content={
                        "error": True,
                        "status_code": 429,
                        "message": "Rate limit exceeded",
                    },
                    headers=headers,
                )

            return await func(request, *args, **kwargs)

        return wrapper

    return decorator
