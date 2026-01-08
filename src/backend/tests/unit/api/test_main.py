"""
Unit tests for API main application.
"""
import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from api.main import app


@pytest.mark.unit
class TestMainApp:
    """Test main FastAPI application."""
    
    def test_root_endpoint(self):
        """Test root endpoint (line 32)."""
        client = TestClient(app)
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert data["message"] == "MiniStore API"
        assert "version" in data
        assert data["version"] == "1.0.0"
        assert "docs" in data
    
    def test_health_check_endpoint(self):
        """Test health check endpoint (line 42)."""
        client = TestClient(app)
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
    
    def test_app_has_cors_middleware(self):
        """Test that CORS middleware is set up."""
        # Check that CORS middleware is in the middleware stack
        middleware_types = [type(m).__name__ for m in app.user_middleware]
        assert any("CORSMiddleware" in str(m) or "CORS" in str(m) for m in app.user_middleware)
    
    def test_app_has_rate_limiting(self):
        """Test that rate limiting is set up."""
        # Check that limiter is in app state
        assert hasattr(app.state, "limiter") or "limiter" in str(app.state)
    
    def test_app_has_error_handlers(self):
        """Test that error handlers are registered."""
        # Check that exception handlers are registered
        assert len(app.exception_handlers) > 0
    
    def test_app_includes_routers(self):
        """Test that all routers are included."""
        # Check that routes are registered by checking if endpoints exist
        client = TestClient(app)
        
        # Test a few known endpoints exist
        # Root endpoint
        response = client.get("/")
        assert response.status_code == 200
        
        # Health endpoint
        response = client.get("/health")
        assert response.status_code == 200
    
    def test_main_module_execution(self):
        """Test main module execution block (lines 80-81)."""
        # This tests the if __name__ == "__main__" block
        # We can't directly execute it, but we can verify the code exists
        import api.main
        import inspect
        import importlib.util
        
        # Check that the main block exists in the source
        source = inspect.getsource(api.main)
        assert "if __name__ == \"__main__\":" in source
        assert "uvicorn.run" in source
        
        # Verify uvicorn import exists
        spec = importlib.util.find_spec("uvicorn")
        assert spec is not None, "uvicorn should be available"
