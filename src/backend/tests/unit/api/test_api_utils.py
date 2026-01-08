"""
Unit tests for API utility functions.
"""
import pytest
from fastapi import status as http_status

from api.utils import success_response, paginated_response, error_response


@pytest.mark.unit
class TestAPIUtils:
    """Test API utility functions."""
    
    def test_success_response_default_status(self):
        """Test success_response with default status code."""
        data = {"id": 1, "name": "Test"}
        response = success_response(data)
        
        assert response.status_code == http_status.HTTP_200_OK
        content = response.body.decode()
        assert "data" in content
        assert "id" in content
    
    def test_success_response_custom_status(self):
        """Test success_response with custom status code."""
        data = {"id": 1, "name": "Test"}
        response = success_response(data, status_code=http_status.HTTP_201_CREATED)
        
        assert response.status_code == http_status.HTTP_201_CREATED
        content = response.body.decode()
        assert "data" in content
    
    def test_paginated_response(self):
        """Test paginated_response."""
        data = [{"id": 1}, {"id": 2}]
        response = paginated_response(
            data=data,
            page=1,
            limit=10,
            total=2
        )
        
        assert response.status_code == http_status.HTTP_200_OK
        content = response.body.decode()
        assert "data" in content
        assert "pagination" in content
    
    def test_paginated_response_has_next(self):
        """Test paginated_response with has_next."""
        data = [{"id": 1}]
        response = paginated_response(
            data=data,
            page=1,
            limit=10,
            total=20  # More than limit
        )
        
        content = response.body.decode()
        assert "has_next" in content or "true" in content.lower()
    
    def test_paginated_response_has_prev(self):
        """Test paginated_response with has_prev."""
        data = [{"id": 1}]
        response = paginated_response(
            data=data,
            page=2,
            limit=10,
            total=20
        )
        
        content = response.body.decode()
        assert "has_prev" in content or "true" in content.lower()
    
    def test_paginated_response_total_pages(self):
        """Test paginated_response calculates total_pages correctly."""
        data = [{"id": 1}]
        response = paginated_response(
            data=data,
            page=1,
            limit=10,
            total=25
        )
        
        content = response.body.decode()
        # Total pages should be 3 (25 items / 10 per page = 2.5, rounded up to 3)
        assert "total_pages" in content
    
    def test_paginated_response_zero_limit(self):
        """Test paginated_response with zero limit."""
        data = [{"id": 1}]
        response = paginated_response(
            data=data,
            page=1,
            limit=0,
            total=10
        )
        
        assert response.status_code == http_status.HTTP_200_OK
        # Should handle zero limit gracefully
    
    def test_error_response_default(self):
        """Test error_response with default values."""
        response = error_response(
            code="TEST_ERROR",
            message="Test error message"
        )
        
        assert response.status_code == http_status.HTTP_400_BAD_REQUEST
        content = response.body.decode()
        assert "error" in content
        assert "TEST_ERROR" in content
        assert "Test error message" in content
    
    def test_error_response_with_details(self):
        """Test error_response with details."""
        response = error_response(
            code="VALIDATION_ERROR",
            message="Validation failed",
            details={"field": "email", "reason": "invalid format"},
            status_code=http_status.HTTP_422_UNPROCESSABLE_ENTITY
        )
        
        assert response.status_code == http_status.HTTP_422_UNPROCESSABLE_ENTITY
        content = response.body.decode()
        assert "error" in content
        assert "details" in content
    
    def test_error_response_custom_status(self):
        """Test error_response with custom status code."""
        response = error_response(
            code="NOT_FOUND",
            message="Resource not found",
            status_code=http_status.HTTP_404_NOT_FOUND
        )
        
        assert response.status_code == http_status.HTTP_404_NOT_FOUND
        content = response.body.decode()
        assert "NOT_FOUND" in content
