"""
API Middleware - Auth, rate limiting, logging, CORS
Clean, modular, production-ready
"""

import time
import hmac
import hashlib
from typing import Dict, Any, Optional, Callable
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import logging
from collections import defaultdict
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


# ========== API KEY AUTHENTICATION ==========

class APIKeyAuth:
    """
    Simple API key authentication
    Header: X-Api-Key
    """
    
    def __init__(self, valid_api_keys: Optional[set] = None):
        """
        Initialize API key auth
        
        Args:
            valid_api_keys: Set of valid API keys (default: load from env)
        """
        import os
        
        if valid_api_keys is None:
            # Load dari environment variable
            env_keys = os.getenv('SHEETCOPILOT_API_KEYS', '')
            self.valid_keys = set(env_keys.split(',')) if env_keys else set()
        else:
            self.valid_keys = valid_api_keys
        
        if not self.valid_keys:
            logger.warning("No API keys configured - API key auth disabled")
            self.enabled = False
        else:
            logger.info(f"API key auth enabled ({len(self.valid_keys)} keys)")
            self.enabled = True
    
    async def verify(self, request: Request) -> bool:
        """
        Verify API key dari request header
        
        Args:
            request: FastAPI request
            
        Returns:
            True if valid
        """
        if not self.enabled:
            return True  # Skip auth jika tidak enabled
        
        api_key = request.headers.get('X-Api-Key')
        
        if not api_key:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing X-Api-Key header"
            )
        
        if api_key not in self.valid_keys:
            logger.warning(f"Invalid API key attempt from {request.client.host}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid API key"
            )
        
        return True


# ========== HMAC SIGNATURE VALIDATION (OPTIONAL) ==========

class HMACAuth:
    """
    HMAC-SHA256 signature validation
    Headers: X-Signature, X-Timestamp
    """
    
    def __init__(self, secret_key: Optional[str] = None, window_seconds: int = 300):
        """
        Initialize HMAC auth
        
        Args:
            secret_key: HMAC secret key (load from env if None)
            window_seconds: Time window untuk replay protection
        """
        import os
        
        self.secret_key = secret_key or os.getenv('SHEETCOPILOT_HMAC_SECRET')
        self.window_seconds = window_seconds
        
        if not self.secret_key:
            logger.warning("No HMAC secret configured - HMAC auth disabled")
            self.enabled = False
        else:
            logger.info("HMAC auth enabled")
            self.enabled = True
    
    async def verify(self, request: Request, body: bytes) -> bool:
        """
        Verify HMAC signature
        
        Args:
            request: FastAPI request
            body: Request body bytes
            
        Returns:
            True if valid
        """
        if not self.enabled:
            return True
        
        signature = request.headers.get('X-Signature')
        timestamp = request.headers.get('X-Timestamp')
        
        if not signature or not timestamp:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing X-Signature or X-Timestamp header"
            )
        
        # Check timestamp (replay attack protection)
        try:
            ts = int(timestamp)
            now = int(time.time())
            if abs(now - ts) > self.window_seconds:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Request timestamp expired"
                )
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid timestamp format"
            )
        
        # Compute expected signature
        message = f"{timestamp}.{body.decode('utf-8')}"
        expected_signature = hmac.new(
            self.secret_key.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        # Compare signatures (constant-time)
        if not hmac.compare_digest(signature, expected_signature):
            logger.warning(f"Invalid HMAC signature from {request.client.host}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid signature"
            )
        
        return True


# ========== RATE LIMITING ==========

class RateLimiter:
    """
    Token bucket rate limiter
    In-memory (for distributed use Redis)
    """
    
    def __init__(
        self,
        requests_per_minute: int = 60,
        requests_per_hour: int = 1000
    ):
        """
        Initialize rate limiter
        
        Args:
            requests_per_minute: Max requests per minute per IP
            requests_per_hour: Max requests per hour per IP
        """
        self.rpm_limit = requests_per_minute
        self.rph_limit = requests_per_hour
        
        # Track requests: {ip: [(timestamp, count), ...]}
        self.minute_buckets: Dict[str, list] = defaultdict(list)
        self.hour_buckets: Dict[str, list] = defaultdict(list)
        
        logger.info(f"Rate limiter: {requests_per_minute}/min, {requests_per_hour}/hour")
    
    async def check(self, request: Request) -> bool:
        """
        Check rate limit for request
        
        Args:
            request: FastAPI request
            
        Returns:
            True if allowed
        """
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"
        
        now = datetime.utcnow()
        
        # Check minute limit
        minute_ago = now - timedelta(minutes=1)
        self.minute_buckets[client_ip] = [
            (ts, count) for ts, count in self.minute_buckets[client_ip]
            if ts > minute_ago
        ]
        
        minute_requests = sum(count for _, count in self.minute_buckets[client_ip])
        if minute_requests >= self.rpm_limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded: {self.rpm_limit} requests/minute"
            )
        
        # Check hour limit
        hour_ago = now - timedelta(hours=1)
        self.hour_buckets[client_ip] = [
            (ts, count) for ts, count in self.hour_buckets[client_ip]
            if ts > hour_ago
        ]
        
        hour_requests = sum(count for _, count in self.hour_buckets[client_ip])
        if hour_requests >= self.rph_limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded: {self.rph_limit} requests/hour"
            )
        
        # Add current request
        self.minute_buckets[client_ip].append((now, 1))
        self.hour_buckets[client_ip].append((now, 1))
        
        return True
    
    def get_stats(self) -> Dict[str, Any]:
        """Get rate limiter stats"""
        return {
            'rpm_limit': self.rpm_limit,
            'rph_limit': self.rph_limit,
            'active_ips': len(self.minute_buckets)
        }


# ========== REQUEST LOGGING MIDDLEWARE ==========

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware untuk log semua requests
    """
    
    async def dispatch(self, request: Request, call_next: Callable):
        """
        Log request dan response
        
        Args:
            request: Incoming request
            call_next: Next middleware/handler
            
        Returns:
            Response
        """
        start_time = time.time()
        
        # Log request
        logger.info(f"→ {request.method} {request.url.path} from {request.client.host if request.client else 'unknown'}")
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate duration
            duration = time.time() - start_time
            
            # Log response
            logger.info(f"← {request.method} {request.url.path} {response.status_code} ({duration:.3f}s)")
            
            # Add custom headers
            response.headers["X-Process-Time"] = f"{duration:.3f}"
            
            return response
            
        except Exception as e:
            duration = time.time() - start_time
            logger.error(f"✗ {request.method} {request.url.path} ERROR ({duration:.3f}s): {e}")
            raise


# ========== CORS MIDDLEWARE CONFIG ==========

def get_cors_config() -> Dict[str, Any]:
    """
    Get CORS configuration
    
    Returns:
        Dict untuk CORSMiddleware
    """
    import os
    
    # Load allowed origins dari env
    allowed_origins_env = os.getenv('SHEETCOPILOT_ALLOWED_ORIGINS', '')
    
    if allowed_origins_env:
        allowed_origins = [origin.strip() for origin in allowed_origins_env.split(',')]
    else:
        # Default: allow Google Apps Script domains
        allowed_origins = [
            "https://script.google.com",
            "https://*.googleusercontent.com",
            "http://localhost:3000",  # Dev
            "http://localhost:8000"   # Dev
        ]
    
    return {
        "allow_origins": allowed_origins,
        "allow_credentials": True,
        "allow_methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["*"],
        "expose_headers": ["X-Process-Time", "X-Request-Id"],
        "max_age": 3600
    }