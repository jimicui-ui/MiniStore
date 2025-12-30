"""
Unit tests for validation utilities.
"""
import pytest
from domain.exceptions import ValidationError
from utils.validation import (
    validate_email_address,
    validate_phone_number,
    validate_positive_number,
    validate_percentage,
    validate_tax_rate
)


def test_validate_email_address_success():
    """Test successful email validation."""
    # Use a real email domain that accepts email
    email = validate_email_address("test@gmail.com")
    assert email == "test@gmail.com"
    
    email = validate_email_address("user.name+tag@gmail.com")
    assert "@" in email


def test_validate_email_address_invalid():
    """Test email validation with invalid email."""
    with pytest.raises(ValidationError):
        validate_email_address("invalid-email")
    
    with pytest.raises(ValidationError):
        validate_email_address("@example.com")
    
    with pytest.raises(ValidationError):
        validate_email_address("test@")


def test_validate_phone_number_success():
    """Test successful phone number validation."""
    phone = validate_phone_number("1234567890")
    assert phone == "1234567890"
    
    phone = validate_phone_number("(123) 456-7890")
    assert phone == "(123) 456-7890"
    
    phone = validate_phone_number("+1-123-456-7890")
    assert phone == "+1-123-456-7890"
    
    phone = validate_phone_number(None)
    assert phone is None


def test_validate_phone_number_invalid():
    """Test phone number validation with invalid numbers."""
    with pytest.raises(ValidationError):
        validate_phone_number("123")  # Too short
    
    with pytest.raises(ValidationError):
        validate_phone_number("1234567890123456")  # Too long
    
    with pytest.raises(ValidationError):
        validate_phone_number("abc1234567")  # Contains letters


def test_validate_positive_number_success():
    """Test successful positive number validation."""
    validate_positive_number(1.0)
    validate_positive_number(0.1)
    validate_positive_number(100)


def test_validate_positive_number_invalid():
    """Test positive number validation with negative numbers."""
    with pytest.raises(ValidationError):
        validate_positive_number(-1.0)
    
    with pytest.raises(ValidationError):
        validate_positive_number(-0.1)


def test_validate_percentage_success():
    """Test successful percentage validation."""
    validate_percentage(0)
    validate_percentage(50)
    validate_percentage(100)


def test_validate_percentage_invalid():
    """Test percentage validation with invalid values."""
    with pytest.raises(ValidationError):
        validate_percentage(-1)
    
    with pytest.raises(ValidationError):
        validate_percentage(101)


def test_validate_tax_rate_success():
    """Test successful tax rate validation."""
    validate_tax_rate(0.0)
    validate_tax_rate(0.1)
    validate_tax_rate(1.0)


def test_validate_tax_rate_invalid():
    """Test tax rate validation with invalid values."""
    with pytest.raises(ValidationError):
        validate_tax_rate(-0.1)
    
    with pytest.raises(ValidationError):
        validate_tax_rate(1.1)

