"""
Unit tests for validation utilities.
"""
import pytest
from utils.validation import (
    validate_email_address,
    validate_phone_number,
    validate_positive_number,
    validate_percentage,
    validate_tax_rate
)
from domain.exceptions import ValidationError


@pytest.mark.unit
class TestEmailValidation:
    """Test email validation."""
    
    def test_valid_email(self):
        """Test that valid email addresses pass validation."""
        email = "test@example.com"
        result = validate_email_address(email)
        
        assert result == "test@example.com"
    
    def test_valid_email_uppercase(self):
        """Test that uppercase email is normalized."""
        email = "TEST@EXAMPLE.COM"
        result = validate_email_address(email)
        
        # Email validator normalizes domain to lowercase but may keep local part
        assert result == "TEST@example.com" or result.lower() == "test@example.com"
    
    def test_valid_email_with_plus(self):
        """Test email with plus sign."""
        email = "test+tag@example.com"
        result = validate_email_address(email)
        
        assert result is not None
    
    def test_invalid_email_no_at(self):
        """Test that email without @ fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_email_address("invalidemail.com")
        
        assert "Invalid email address" in str(exc_info.value)
    
    def test_invalid_email_no_domain(self):
        """Test that email without domain fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_email_address("test@")
        
        assert "Invalid email address" in str(exc_info.value)
    
    def test_invalid_email_empty(self):
        """Test that empty email fails."""
        with pytest.raises(ValidationError):
            validate_email_address("")


@pytest.mark.unit
class TestPhoneValidation:
    """Test phone number validation."""
    
    def test_valid_phone(self):
        """Test that valid phone number passes."""
        phone = "1234567890"
        result = validate_phone_number(phone)
        
        assert result == phone
    
    def test_valid_phone_with_formatting(self):
        """Test that phone with formatting characters passes."""
        phone = "(123) 456-7890"
        result = validate_phone_number(phone)
        
        assert result == phone
    
    def test_valid_phone_international(self):
        """Test international phone number."""
        phone = "+1-123-456-7890"
        result = validate_phone_number(phone)
        
        assert result == phone
    
    def test_phone_none(self):
        """Test that None phone returns None."""
        result = validate_phone_number(None)
        
        assert result is None
    
    def test_invalid_phone_too_short(self):
        """Test that phone too short fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_phone_number("12345")
        
        assert "between 10 and 15 digits" in str(exc_info.value)
    
    def test_invalid_phone_too_long(self):
        """Test that phone too long fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_phone_number("1" * 20)
        
        assert "between 10 and 15 digits" in str(exc_info.value)
    
    def test_invalid_phone_letters(self):
        """Test that phone with letters fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_phone_number("123-456-ABCD")
        
        assert "must contain only digits" in str(exc_info.value)


@pytest.mark.unit
class TestNumberValidation:
    """Test number validation functions."""
    
    def test_validate_positive_number_valid(self):
        """Test that positive number passes."""
        validate_positive_number(10.0)
        validate_positive_number(0.0)
        validate_positive_number(0.01)
        # Should not raise
    
    def test_validate_positive_number_negative(self):
        """Test that negative number fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_positive_number(-1.0)
        
        assert "must be positive" in str(exc_info.value)
    
    def test_validate_positive_number_custom_field_name(self):
        """Test with custom field name."""
        with pytest.raises(ValidationError) as exc_info:
            validate_positive_number(-1.0, field_name="price")
        
        assert "price must be positive" in str(exc_info.value)
    
    def test_validate_percentage_valid(self):
        """Test that valid percentage passes."""
        validate_percentage(0.0)
        validate_percentage(50.0)
        validate_percentage(100.0)
        # Should not raise
    
    def test_validate_percentage_negative(self):
        """Test that negative percentage fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_percentage(-1.0)
        
        assert "must be between 0 and 100" in str(exc_info.value)
    
    def test_validate_percentage_over_100(self):
        """Test that percentage over 100 fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_percentage(101.0)
        
        assert "must be between 0 and 100" in str(exc_info.value)
    
    def test_validate_tax_rate_valid(self):
        """Test that valid tax rate passes."""
        validate_tax_rate(0.0)
        validate_tax_rate(0.10)
        validate_tax_rate(1.0)
        # Should not raise
    
    def test_validate_tax_rate_negative(self):
        """Test that negative tax rate fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_tax_rate(-0.1)
        
        assert "must be between 0 and 1" in str(exc_info.value)
    
    def test_validate_tax_rate_over_one(self):
        """Test that tax rate over 1 fails."""
        with pytest.raises(ValidationError) as exc_info:
            validate_tax_rate(1.1)
        
        assert "must be between 0 and 1" in str(exc_info.value)
