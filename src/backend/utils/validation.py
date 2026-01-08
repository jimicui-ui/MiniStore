"""
Validation utilities for common validation tasks.
"""
from typing import Optional
from email_validator import validate_email, EmailNotValidError
from domain.exceptions import ValidationError


def validate_email_address(email: str) -> str:
    """Validate email address format."""
    try:
        validated = validate_email(email, check_deliverability=False)
        return validated.normalized
    except EmailNotValidError as e:
        raise ValidationError(f"Invalid email address: {str(e)}")


def validate_phone_number(phone: Optional[str]) -> Optional[str]:
    """Validate phone number format (basic validation)."""
    if phone is None:
        return None
    
    # Remove common formatting characters
    cleaned = phone.replace(" ", "").replace("-", "").replace("(", "").replace(")", "").replace("+", "")
    
    # Basic validation: should be digits and reasonable length
    if not cleaned.isdigit():
        raise ValidationError("Phone number must contain only digits and formatting characters")
    
    if len(cleaned) < 10 or len(cleaned) > 15:
        raise ValidationError("Phone number must be between 10 and 15 digits")
    
    return phone


def validate_positive_number(value: float, field_name: str = "value") -> None:
    """Validate that a number is positive."""
    if value < 0:
        raise ValidationError(f"{field_name} must be positive")


def validate_percentage(value: float, field_name: str = "percentage") -> None:
    """Validate that a value is a valid percentage (0-100)."""
    if value < 0 or value > 100:
        raise ValidationError(f"{field_name} must be between 0 and 100")


def validate_tax_rate(value: float) -> None:
    """Validate tax rate (0-1)."""
    if value < 0 or value > 1:
        raise ValidationError("Tax rate must be between 0 and 1")

