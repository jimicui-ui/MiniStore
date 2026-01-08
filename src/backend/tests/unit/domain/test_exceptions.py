"""
Unit tests for domain exceptions.
"""
import pytest
from domain.exceptions import (
    DomainException,
    ValidationError,
    NotFoundError,
    UnauthorizedError,
    BusinessRuleError,
    ConflictError
)


@pytest.mark.unit
class TestDomainExceptions:
    """Test domain exception classes."""
    
    def test_domain_exception(self):
        """Test base domain exception."""
        exc = DomainException("Test error")
        assert str(exc) == "Test error"
    
    def test_validation_error(self):
        """Test validation error."""
        exc = ValidationError("Invalid input")
        assert exc.message == "Invalid input"
        assert exc.details == {}
    
    def test_validation_error_with_details(self):
        """Test validation error with details."""
        details = {"field": "email", "reason": "invalid format"}
        exc = ValidationError("Validation failed", details)
        assert exc.message == "Validation failed"
        assert exc.details == details
    
    def test_not_found_error(self):
        """Test not found error."""
        exc = NotFoundError("Product", 123)
        assert exc.resource_type == "Product"
        assert exc.resource_id == 123
        assert "Product not found" in str(exc)
        assert "123" in str(exc)
    
    def test_not_found_error_no_id(self):
        """Test not found error without ID."""
        exc = NotFoundError("Product")
        assert exc.resource_type == "Product"
        assert exc.resource_id is None
        assert "Product not found" in str(exc)
    
    def test_unauthorized_error(self):
        """Test unauthorized error."""
        exc = UnauthorizedError("Access denied")
        assert "Access denied" in str(exc)
    
    def test_business_rule_error(self):
        """Test business rule error."""
        exc = BusinessRuleError("Rule violated")
        assert "Rule violated" in str(exc)
    
    def test_conflict_error(self):
        """Test conflict error."""
        exc = ConflictError("Resource conflict")
        assert "Resource conflict" in str(exc)
