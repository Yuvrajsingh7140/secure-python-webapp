#!/usr/bin/env python3
"""
Rate limiting module for DDoS protection and abuse prevention.
Implements various rate limiting strategies.
"""

import time
import json
from collections import defaultdict, deque
from datetime import datetime, timedelta
from flask import current_app, request
import redis
import hashlib

# In-memory rate limiting for development
_rate_limit_storage = defaultdict(lambda: defaultdict(deque))
_rate_limit_counts = defaultdict(lambda: defaultdict(int))

def get_redis_client():
    """Get Redis client for rate limiting storage."""
    try:
        redis_url = current_app.config.get('RATELIMIT_STORAGE_URL', 'redis://localhost:6379/0')
        if redis_url.startswith('redis://'):
            return redis.from_url(redis_url)
        else:
            return None  # Use in-memory storage
    except Exception:
        return None

def get_client_identifier():
    """Get unique identifier for the client."""
    # Combine IP address with User-Agent for better identification
    ip = request.environ.get('HTTP_X_FORWARDED_FOR', request.environ.get('REMOTE_ADDR', 'unknown'))
    user_agent = request.headers.get('User-Agent', '')

    # Create hash of IP + User-Agent for privacy
    identifier = hashlib.sha256(f"{ip}:{user_agent}".encode()).hexdigest()[:16]
    return identifier

def check_rate_limit(key, limit, window, identifier=None):
    """
    Check if request is within rate limit.

    Args:
        key (str): Rate limit key (e.g., 'login', 'api_call')
        limit (int): Maximum number of requests
        window (int): Time window in seconds
        identifier (str): Client identifier (optional)

    Returns:
        bool: True if within limit, False if exceeded
    """
    if identifier is None:
        identifier = get_client_identifier()

    rate_key = f"{key}:{identifier}"
    current_time = int(time.time())

    redis_client = get_redis_client()

    if redis_client:
        return _check_rate_limit_redis(redis_client, rate_key, limit, window, current_time)
    else:
        return _check_rate_limit_memory(rate_key, limit, window, current_time)

def _check_rate_limit_redis(redis_client, key, limit, window, current_time):
    """Redis-based rate limiting using sliding window."""
    try:
        pipeline = redis_client.pipeline()

        # Remove expired entries
        pipeline.zremrangebyscore(key, 0, current_time - window)

        # Count current requests
        pipeline.zcard(key)

        # Add current request
        pipeline.zadd(key, {str(current_time): current_time})

        # Set expiration
        pipeline.expire(key, window)

        results = pipeline.execute()
        current_count = results[1]

        return current_count < limit
    except Exception as e:
        current_app.logger.error(f"Redis rate limiting error: {str(e)}")
        return True  # Allow request if Redis is down

def _check_rate_limit_memory(key, limit, window, current_time):
    """In-memory rate limiting using sliding window."""
    requests = _rate_limit_storage[key]['requests']

    # Remove expired requests
    while requests and requests[0] <= current_time - window:
        requests.popleft()

    # Check if limit exceeded
    if len(requests) >= limit:
        return False

    # Add current request
    requests.append(current_time)
    return True

def get_rate_limit_status(key, limit, window, identifier=None):
    """
    Get current rate limit status for a key.

    Args:
        key (str): Rate limit key
        limit (int): Maximum number of requests
        window (int): Time window in seconds
        identifier (str): Client identifier (optional)

    Returns:
        dict: Rate limit status information
    """
    if identifier is None:
        identifier = get_client_identifier()

    rate_key = f"{key}:{identifier}"
    current_time = int(time.time())

    redis_client = get_redis_client()

    if redis_client:
        try:
            # Get current count
            current_count = redis_client.zcount(rate_key, current_time - window, current_time)

            # Get oldest request time
            oldest_requests = redis_client.zrange(rate_key, 0, 0, withscores=True)
            reset_time = None
            if oldest_requests:
                reset_time = int(oldest_requests[0][1]) + window

            return {
                'limit': limit,
                'remaining': max(0, limit - current_count),
                'reset_time': reset_time,
                'window': window
            }
        except Exception:
            pass

    # Fallback to memory-based status
    requests = _rate_limit_storage[rate_key]['requests']

    # Clean expired requests
    while requests and requests[0] <= current_time - window:
        requests.popleft()

    current_count = len(requests)
    reset_time = requests[0] + window if requests else None

    return {
        'limit': limit,
        'remaining': max(0, limit - current_count),
        'reset_time': reset_time,
        'window': window
    }

def setup_rate_limiting(app):
    """Setup rate limiting for the Flask application."""

    @app.before_request
    def check_global_rate_limit():
        """Global rate limiting for all requests."""
        if request.endpoint in ['static', 'health_check']:
            return  # Skip rate limiting for static files and health checks

        # Global rate limit: 1000 requests per hour per IP
        if not check_rate_limit('global', 1000, 3600):
            current_app.logger.warning(f"Global rate limit exceeded for {get_client_identifier()}")
            return {'error': 'Rate limit exceeded'}, 429

    @app.after_request
    def add_rate_limit_headers(response):
        """Add rate limit headers to response."""
        if request.endpoint not in ['static']:
            try:
                status = get_rate_limit_status('global', 1000, 3600)
                response.headers['X-RateLimit-Limit'] = str(status['limit'])
                response.headers['X-RateLimit-Remaining'] = str(status['remaining'])
                if status['reset_time']:
                    response.headers['X-RateLimit-Reset'] = str(status['reset_time'])
            except Exception:
                pass

        return response

class RateLimitExceeded(Exception):
    """Exception raised when rate limit is exceeded."""

    def __init__(self, message="Rate limit exceeded", retry_after=None):
        self.message = message
        self.retry_after = retry_after
        super().__init__(self.message)

def rate_limit_decorator(key, limit, window):
    """
    Decorator for rate limiting specific functions.

    Args:
        key (str): Rate limit key
        limit (int): Maximum requests
        window (int): Time window in seconds
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            if not check_rate_limit(key, limit, window):
                raise RateLimitExceeded(
                    f"Rate limit exceeded for {key}",
                    retry_after=window
                )
            return func(*args, **kwargs)
        return wrapper
    return decorator

def clean_expired_rate_limits():
    """Clean expired rate limit entries from memory storage."""
    current_time = int(time.time())

    for key in list(_rate_limit_storage.keys()):
        requests = _rate_limit_storage[key]['requests']

        # Remove expired requests
        while requests and requests[0] <= current_time - 3600:  # Clean 1 hour old
            requests.popleft()

        # Remove empty entries
        if not requests:
            del _rate_limit_storage[key]

# Specialized rate limiting functions
def check_login_rate_limit(identifier=None):
    """Check rate limit for login attempts."""
    return check_rate_limit('login', 5, 300, identifier)  # 5 attempts per 5 minutes

def check_api_rate_limit(identifier=None):
    """Check rate limit for API calls."""
    return check_rate_limit('api', 100, 3600, identifier)  # 100 calls per hour

def check_registration_rate_limit(identifier=None):
    """Check rate limit for user registration."""
    return check_rate_limit('register', 3, 3600, identifier)  # 3 registrations per hour

def check_password_reset_rate_limit(identifier=None):
    """Check rate limit for password reset requests."""
    return check_rate_limit('password_reset', 5, 3600, identifier)  # 5 resets per hour
