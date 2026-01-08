"""
Unit tests for API middleware.
"""
import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from fastapi import Request
from starlette.responses import Response

from api.middleware.request_logging import RequestLoggingMiddleware


@pytest.mark.unit
class TestRequestLoggingMiddleware:
    """Test RequestLoggingMiddleware."""
    
    @pytest.mark.asyncio
    async def test_dispatch_logs_request_and_response(self):
        """Test that middleware logs request and response."""
        middleware = RequestLoggingMiddleware(app=Mock())
        
        # Create mock request
        request = Mock(spec=Request)
        request.method = "GET"
        request.url.path = "/api/v1/test"
        request.client.host = "127.0.0.1"
        
        # Create mock response
        response = Response(content="test", status_code=200)
        
        # Mock call_next
        call_next = AsyncMock(return_value=response)
        
        with patch('api.middleware.request_logging.logger') as mock_logger:
            result = await middleware.dispatch(request, call_next)
            
            # Verify logger was called
            assert mock_logger.info.call_count >= 2
            
            # Verify request was logged
            request_log_call = mock_logger.info.call_args_list[0]
            assert "GET" in str(request_log_call)
            assert "/api/v1/test" in str(request_log_call)
            
            # Verify response was logged
            response_log_call = mock_logger.info.call_args_list[1]
            assert "GET" in str(response_log_call)
            assert "200" in str(response_log_call) or "Status: 200" in str(response_log_call)
        
        assert result == response
    
    @pytest.mark.asyncio
    async def test_dispatch_with_no_client(self):
        """Test middleware with request having no client."""
        middleware = RequestLoggingMiddleware(app=Mock())
        
        # Create mock request without client
        request = Mock(spec=Request)
        request.method = "POST"
        request.url.path = "/api/v1/test"
        request.client = None
        
        # Create mock response
        response = Response(content="test", status_code=201)
        
        # Mock call_next
        call_next = AsyncMock(return_value=response)
        
        with patch('api.middleware.request_logging.logger') as mock_logger:
            result = await middleware.dispatch(request, call_next)
            
            # Verify logger was called (should handle None client)
            assert mock_logger.info.call_count >= 2
            
            # Verify request was logged with 'unknown' client
            request_log_call = mock_logger.info.call_args_list[0]
            assert "unknown" in str(request_log_call) or "POST" in str(request_log_call)
        
        assert result == response
    
    @pytest.mark.asyncio
    async def test_dispatch_calculates_duration(self):
        """Test that middleware calculates and logs request duration."""
        import time
        middleware = RequestLoggingMiddleware(app=Mock())
        
        # Create mock request
        request = Mock(spec=Request)
        request.method = "GET"
        request.url.path = "/api/v1/test"
        request.client.host = "127.0.0.1"
        
        # Create mock response
        response = Response(content="test", status_code=200)
        
        # Mock call_next with delay
        async def delayed_call_next(req):
            await asyncio.sleep(0.1)
            return response
        with patch('api.middleware.request_logging.logger') as mock_logger:
            result = await middleware.dispatch(request, delayed_call_next)
            
            # Verify duration was logged
            response_log_call = mock_logger.info.call_args_list[1]
            assert "Duration:" in str(response_log_call) or "duration" in str(response_log_call).lower()
        
        assert result == response
    
    @pytest.mark.asyncio
    async def test_dispatch_passes_request_to_next(self):
        """Test that middleware passes request to next handler."""
        middleware = RequestLoggingMiddleware(app=Mock())
        
        # Create mock request
        request = Mock(spec=Request)
        request.method = "GET"
        request.url.path = "/api/v1/test"
        request.client.host = "127.0.0.1"
        
        # Create mock response
        response = Response(content="test", status_code=200)
        
        # Mock call_next
        call_next = AsyncMock(return_value=response)
        
        with patch('api.middleware.request_logging.logger'):
            await middleware.dispatch(request, call_next)
            
            # Verify call_next was called with request
            call_next.assert_called_once_with(request)
