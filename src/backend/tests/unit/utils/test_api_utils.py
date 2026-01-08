"""
Unit tests for API utility functions.
"""
import pytest
from fastapi import status
from api.utils import success_response, paginated_response, error_response


@pytest.mark.unit
class TestAPIUtils:
    """Test API utility functions."""
    
    def test_success_response(self):
        """Test creating success response."""
        data = {"id": 1, "name": "Test"}
        response = success_response(data)
        
        assert response.status_code == 200
        content = response.body.decode()
        assert "data" in content
        assert "Test" in content
    
    def test_success_response_custom_status(self):
        """Test success response with custom status code."""
        data = {"id": 1}
        response = success_response(data, status_code=201)
        
        assert response.status_code == 201
    
    def test_paginated_response(self):
        """Test creating paginated response."""
        import json
        data = [{"id": 1}, {"id": 2}]
        response = paginated_response(data, page=1, limit=20, total=2)
        
        assert response.status_code == 200
        content = json.loads(response.body.decode())
        assert "data" in content
        assert "pagination" in content
        assert content["pagination"]["page"] == 1
        assert content["pagination"]["total"] == 2
    
    def test_paginated_response_has_next(self):
        """Test paginated response with has_next."""
        import json
        data = [{"id": i} for i in range(20)]
        response = paginated_response(data, page=1, limit=20, total=50)
        
        content = json.loads(response.body.decode())
        assert content["pagination"]["has_next"] is True
        assert content["pagination"]["has_prev"] is False
    
    def test_paginated_response_has_prev(self):
        """Test paginated response with has_prev."""
        import json
        data = [{"id": i} for i in range(20)]
        response = paginated_response(data, page=2, limit=20, total=50)
        
        content = json.loads(response.body.decode())
        assert content["pagination"]["has_next"] is True
        assert content["pagination"]["has_prev"] is True
    
    def test_paginated_response_total_pages(self):
        """Test paginated response calculates total pages correctly."""
        import json
        data = [{"id": 1}]
        response = paginated_response(data, page=1, limit=20, total=45)
        
        content = json.loads(response.body.decode())
        assert content["pagination"]["total_pages"] == 3
    
    def test_error_response(self):
        """Test creating error response."""
        response = error_response(
            code="VALIDATION_ERROR",
            message="Invalid input",
            status_code=400
        )
        
        assert response.status_code == 400
        content = response.body.decode()
        assert "error" in content
        assert "VALIDATION_ERROR" in content
        assert "Invalid input" in content
    
    def test_error_response_with_details(self):
        """Test error response with details."""
        details = {"field": "email", "reason": "invalid format"}
        response = error_response(
            code="VALIDATION_ERROR",
            message="Validation failed",
            details=details,
            status_code=422
        )
        
        assert response.status_code == 422
        content = response.body.decode()
        assert "details" in content
