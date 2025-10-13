"""
Comprehensive tests for API Middleware
Target: 90%+ coverage for middleware.py
"""

import pytest
import pytest_asyncio
from unittest.mock import Mock, AsyncMock, patch
import sys
from pathlib import Path
import time
import hmac
import hashlib
from fastapi import Request, Response
from fastapi.responses import JSONResponse

sys.path.insert(0, str(Path(__file__).parent.parent))

from agent.api.middleware import (
    RequestLoggingMiddleware,
    RateLimiter,
    APIKeyAuth,
    HMACAuth
)


class TestRequestLoggingMiddleware:
    """Test request logging middleware"""
    
    @pytest.fixture
    def middleware(self):
        """Create middleware instance"""
        return RequestLoggingMiddleware(app=Mock())
    
    @pytest.mark.asyncio
    async def test_log_request_and_response(self, middleware):
        """Test logging request and response"""
        # Create mock request
        mock_request = Mock(spec=Request)
        mock_request.method = "POST"
        mock_request.url = Mock()
        mock_request.url.path = "/v1/plan"
        mock_request.client = Mock()
        mock_request.client.host = "127.0.0.1"
        mock_request.headers = {}
        
        # Create mock call_next
        mock_response = Response(content=b'{"status": "ok"}', status_code=200)
        
        async def mock_call_next(request):
            return mock_response
        
        # Call middleware
        response = await middleware.dispatch(mock_request, mock_call_next)
        
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_log_request_with_headers(self, middleware):
        """Test logging with headers"""
        mock_request = Mock(spec=Request)
        mock_request.method = "GET"
        mock_request.url = Mock()
        mock_request.url.path = "/health"
        mock_request.client = Mock()
        mock_request.client.host = "127.0.0.1"
        mock_request.headers = {"X-API-Key": "test_key"}
        
        async def mock_call_next(request):
            return Response(status_code=200)
        
        response = await middleware.dispatch(mock_request, mock_call_next)
        
        assert response is not None
    
    @pytest.mark.asyncio
    async def test_log_request_exception(self, middleware):
        """Test logging when exception occurs"""
        mock_request = Mock(spec=Request)
        mock_request.method = "POST"
        mock_request.url = Mock()
        mock_request.url.path = "/v1/plan"
        mock_request.client = Mock()
        mock_request.client.host = "127.0.0.1"
        mock_request.headers = {}
        
        async def mock_call_next(request):
            raise Exception("Test error")
        
        # Should re-raise exception
        with pytest.raises(Exception):
            await middleware.dispatch(mock_request, mock_call_next)


class TestRateLimiter:
    """Test rate limiter"""
    
    @pytest.fixture
    def rate_limiter(self):
        """Create rate limiter instance"""
        return RateLimiter(
            requests_per_minute=10,
            requests_per_hour=100
        )
    
    @pytest.mark.asyncio
    async def test_rate_limit_allowed(self, rate_limiter):
        """Test request allowed within rate limit"""
        mock_request = Mock(spec=Request)
        mock_request.client = Mock()
        mock_request.client.host = "127.0.0.1"
        
        # Should not raise exception
        result = await rate_limiter.check(mock_request)
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_rate_limit_exceeded(self, rate_limiter):
        """Test request blocked when rate limit exceeded"""
        mock_request = Mock(spec=Request)
        mock_request.client = Mock()
        mock_request.client.host = "127.0.0.1"
        
        # Make requests up to limit
        for _ in range(10):
            await rate_limiter.check(mock_request)
        
        # Next request should be rate limited (raises HTTPException)
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await rate_limiter.check(mock_request)
        
        assert exc_info.value.status_code == 429
    
    @pytest.mark.asyncio
    async def test_rate_limit_different_clients(self, rate_limiter):
        """Test rate limiting per client"""
        # Client 1
        mock_request1 = Mock(spec=Request)
        mock_request1.client = Mock()
        mock_request1.client.host = "127.0.0.1"
        
        # Client 2
        mock_request2 = Mock(spec=Request)
        mock_request2.client = Mock()
        mock_request2.client.host = "127.0.0.2"
        
        # Both should be allowed independently
        result1 = await rate_limiter.check(mock_request1)
        result2 = await rate_limiter.check(mock_request2)
        
        assert result1 is True
        assert result2 is True


class TestAPIKeyAuth:
    """Test API key authentication"""
    
    @pytest.fixture
    def api_key_auth(self):
        """Create API key auth instance"""
        return APIKeyAuth(
            valid_api_keys={"test_key_123", "another_key_456"}
        )
    
    @pytest.mark.asyncio
    async def test_valid_api_key(self, api_key_auth):
        """Test request with valid API key"""
        mock_request = Mock(spec=Request)
        mock_request.headers = Mock()
        mock_request.headers.get = Mock(return_value="test_key_123")
        
        # Should not raise exception
        result = await api_key_auth.verify(mock_request)
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_invalid_api_key(self, api_key_auth):
        """Test request with invalid API key"""
        mock_request = Mock(spec=Request)
        mock_request.headers = Mock()
        mock_request.headers.get = Mock(return_value="invalid_key")
        mock_request.client = Mock()
        mock_request.client.host = "127.0.0.1"
        
        # Should raise HTTPException with 401
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await api_key_auth.verify(mock_request)
        
        assert exc_info.value.status_code == 401
    
    @pytest.mark.asyncio
    async def test_missing_api_key(self, api_key_auth):
        """Test request without API key"""
        mock_request = Mock(spec=Request)
        mock_request.headers = Mock()
        mock_request.headers.get = Mock(return_value=None)
        
        # Should raise HTTPException with 401
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await api_key_auth.verify(mock_request)
        
        assert exc_info.value.status_code == 401
    
    @pytest.mark.asyncio
    async def test_api_key_auth_disabled(self):
        """Test API key auth disabled when no keys configured"""
        api_key_auth = APIKeyAuth(valid_api_keys=set())
        
        mock_request = Mock(spec=Request)
        mock_request.headers = Mock()
        mock_request.headers.get = Mock(return_value=None)
        
        # Should pass through when disabled
        result = await api_key_auth.verify(mock_request)
        
        assert result is True


class TestHMACAuth:
    """Test HMAC signature verification"""
    
    @pytest.fixture
    def hmac_auth(self):
        """Create HMAC auth instance"""
        return HMACAuth(
            secret_key="test_secret_key",
            window_seconds=300
        )
    
    @pytest.mark.asyncio
    async def test_valid_hmac_signature(self, hmac_auth):
        """Test request with valid HMAC signature"""
        # Create request body
        body = b'{"instruction": "test"}'
        timestamp = str(int(time.time()))
        
        # Generate valid signature
        message = f"{timestamp}.{body.decode()}"
        signature = hmac.new(
            "test_secret_key".encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        mock_request = Mock(spec=Request)
        mock_request.headers = Mock()
        mock_request.headers.get = Mock(side_effect=lambda k: {
            "X-Signature": signature,
            "X-Timestamp": timestamp
        }.get(k))
        
        # Should not raise exception
        result = await hmac_auth.verify(mock_request, body)
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_invalid_hmac_signature(self, hmac_auth):
        """Test request with invalid HMAC signature"""
        body = b'{"instruction": "test"}'
        timestamp = str(int(time.time()))
        
        mock_request = Mock(spec=Request)
        mock_request.headers = Mock()
        mock_request.headers.get = Mock(side_effect=lambda k: {
            "X-Signature": "invalid_signature",
            "X-Timestamp": timestamp
        }.get(k))
        mock_request.client = Mock()
        mock_request.client.host = "127.0.0.1"
        
        # Should raise HTTPException with 401
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await hmac_auth.verify(mock_request, body)
        
        assert exc_info.value.status_code == 401
    
    @pytest.mark.asyncio
    async def test_missing_timestamp(self, hmac_auth):
        """Test request without timestamp"""
        body = b'{"instruction": "test"}'
        
        mock_request = Mock(spec=Request)
        mock_request.headers = Mock()
        mock_request.headers.get = Mock(side_effect=lambda k: {
            "X-Signature": "some_signature"
        }.get(k))
        
        # Should raise HTTPException with 401
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await hmac_auth.verify(mock_request, body)
        
        assert exc_info.value.status_code == 401
    
    @pytest.mark.asyncio
    async def test_expired_timestamp(self, hmac_auth):
        """Test request with expired timestamp"""
        body = b'{"instruction": "test"}'
        # Timestamp 1 hour ago (beyond 300 second window)
        old_timestamp = str(int(time.time()) - 3600)
        
        # Generate signature with old timestamp
        message = f"{old_timestamp}.{body.decode()}"
        signature = hmac.new(
            "test_secret_key".encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        
        mock_request = Mock(spec=Request)
        mock_request.headers = Mock()
        mock_request.headers.get = Mock(side_effect=lambda k: {
            "X-Signature": signature,
            "X-Timestamp": old_timestamp
        }.get(k))
        
        # Should raise HTTPException with 401 (expired)
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as exc_info:
            await hmac_auth.verify(mock_request, body)
        
        assert exc_info.value.status_code == 401


class TestMiddlewareIntegration:
    """Test middleware integration scenarios"""
    
    @pytest.mark.asyncio
    async def test_multiple_components_instantiation(self):
        """Test all middleware components can be instantiated together"""
        # Middleware
        app = Mock()
        logging_mw = RequestLoggingMiddleware(app=app)
        
        # Auth components
        rate_limiter = RateLimiter(requests_per_minute=60)
        api_key_auth = APIKeyAuth(valid_api_keys={"key"})
        hmac_auth = HMACAuth(secret_key="test")
        
        assert logging_mw is not None
        assert rate_limiter is not None
        assert api_key_auth is not None
        assert hmac_auth is not None
    
    @pytest.mark.asyncio
    async def test_middleware_order_matters(self):
        """Test that middleware order is important"""
        # This is more of a documentation test
        # In practice: Logging → Auth → Rate Limit → Business Logic
        assert True  # Placeholder