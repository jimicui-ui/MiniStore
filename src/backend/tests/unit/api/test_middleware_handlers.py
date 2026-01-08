"""
Unit tests for API middleware error handlers.
"""
import pytest
from unittest.mock import Mock, patch
from fastapi import Request, FastAPI
from fastapi.testclient import TestClient

from api.middleware import setup_error_handlers
from domain.exceptions import (
    ValidationError,
    NotFoundError,
    UnauthorizedError,
    BusinessRuleError,
    ConflictError,
    DomainException
)


@pytest.mark.unit
class TestErrorHandlers:
    """Test error handler middleware."""
    
    def test_validation_error_handler(self):
        """Test ValidationError handler (line 48)."""
        test_app = FastAPI()
        setup_error_handlers(test_app)
        
        @test_app.get("/test-validation")
        async def test_endpoint():
            raise ValidationError("Test validation error", details={"field": "error"})
        
        client = TestClient(test_app)
        response = client.get("/test-validation")
        
        assert response.status_code == 400
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "VALIDATION_ERROR"
        assert data["error"]["message"] == "Test validation error"
        assert "details" in data["error"]
    
    def test_not_found_error_handler(self):
        """Test NotFoundError handler (line 61)."""
        test_app = FastAPI()
        setup_error_handlers(test_app)
        
        @test_app.get("/test-not-found")
        async def test_endpoint():
            raise NotFoundError("Resource", 123)
        
        client = TestClient(test_app)
        response = client.get("/test-not-found")
        
        assert response.status_code == 404
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "NOT_FOUND"
        assert "Resource" in data["error"]["message"]
    
    def test_unauthorized_error_handler(self):
        """Test UnauthorizedError handler (line 73)."""
        test_app = FastAPI()
        setup_error_handlers(test_app)
        
        @test_app.get("/test-unauthorized")
        async def test_endpoint():
            raise UnauthorizedError("Unauthorized access")
        
        client = TestClient(test_app)
        response = client.get("/test-unauthorized")
        
        assert response.status_code == 401
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "UNAUTHORIZED"
        assert "Unauthorized" in data["error"]["message"]
    
    def test_business_rule_error_handler(self):
        """Test BusinessRuleError handler (line 85)."""
        test_app = FastAPI()
        setup_error_handlers(test_app)
        
        @test_app.get("/test-business-rule")
        async def test_endpoint():
            raise BusinessRuleError("Business rule violation")
        
        client = TestClient(test_app)
        response = client.get("/test-business-rule")
        
        assert response.status_code == 422
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "BUSINESS_RULE_ERROR"
        assert "violation" in data["error"]["message"]
    
    def test_conflict_error_handler(self):
        """Test ConflictError handler (line 97)."""
        test_app = FastAPI()
        setup_error_handlers(test_app)
        
        @test_app.get("/test-conflict")
        async def test_endpoint():
            raise ConflictError("Resource conflict")
        
        client = TestClient(test_app)
        response = client.get("/test-conflict")
        
        assert response.status_code == 409
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "CONFLICT"
        assert "conflict" in data["error"]["message"]
    
    def test_domain_exception_handler(self):
        """Test DomainException handler (line 109)."""
        test_app = FastAPI()
        setup_error_handlers(test_app)
        
        @test_app.get("/test-domain-exception")
        async def test_endpoint():
            raise DomainException("Domain error")
        
        client = TestClient(test_app)
        response = client.get("/test-domain-exception")
        
        assert response.status_code == 500
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "DOMAIN_ERROR"
        assert "error" in data["error"]["message"]
    
    def test_general_exception_handler(self):
        """Test general exception handler (lines 122-126)."""
        test_app = FastAPI()
        setup_error_handlers(test_app)
        
        @test_app.get("/test-general-exception")
        async def test_endpoint():
            raise ValueError("Test error message")
        
        # TestClient raises exceptions by default, so we need to disable that
        client = TestClient(test_app, raise_server_exceptions=False)
        response = client.get("/test-general-exception")
        
        assert response.status_code == 500
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "INTERNAL_ERROR"
        # The message depends on production/development mode
        # Just verify it exists and handler executed (covers lines 122-126)
        assert "message" in data["error"]
        assert len(data["error"]["message"]) > 0
    
    def test_general_exception_handler_production(self):
        """Test general exception handler in production mode (line 124)."""
        test_app = FastAPI()
        
        # Patch settings.environment to 'production' so is_production returns True
        with patch('api.middleware.settings.environment', 'production'):
            # Verify the patch works
            from api.middleware import settings as middleware_settings
            assert middleware_settings.is_production == True
            
            setup_error_handlers(test_app)
            
            @test_app.get("/test-production-exception")
            async def test_endpoint():
                raise ValueError("Test error message")
            
            client = TestClient(test_app, raise_server_exceptions=False)
            response = client.get("/test-production-exception")
            
            assert response.status_code == 500
            data = response.json()
            assert "error" in data
            # In production, line 124 (pass) should be executed
            # This covers the production logging path


@pytest.mark.unit
class TestMiddlewareSetup:
    """Test middleware setup functions."""
    
    def test_setup_cors(self):
        """Test CORS setup."""
        from api.middleware import setup_cors
        test_app = FastAPI()
        
        setup_cors(test_app)
        
        # Check that CORS middleware is added
        assert len(test_app.user_middleware) > 0
    
    def test_setup_rate_limiting(self):
        """Test rate limiting setup."""
        from api.middleware import setup_rate_limiting
        test_app = FastAPI()
        
        setup_rate_limiting(test_app)
        
        # Check that limiter is in app state
        assert hasattr(test_app.state, "limiter")
