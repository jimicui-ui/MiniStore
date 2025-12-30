"""
Custom domain exceptions for business logic errors.
"""
from typing import Optional, Dict, Any


class DomainException(Exception):
    """Base exception for domain errors."""
    pass


class ValidationError(DomainException):
    """Raised when validation fails."""
    def __init__(self, message: str, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)


class NotFoundError(DomainException):
    """Raised when a resource is not found."""
    def __init__(self, resource_type: str, resource_id: Optional[Any] = None):
        self.resource_type = resource_type
        self.resource_id = resource_id
        message = f"{resource_type} not found"
        if resource_id is not None:
            message += f": {resource_id}"
        super().__init__(message)


class UnauthorizedError(DomainException):
    """Raised when user is not authorized."""
    pass


class BusinessRuleError(DomainException):
    """Raised when a business rule is violated."""
    pass


class ConflictError(DomainException):
    """Raised when there's a conflict (e.g., duplicate resource)."""
    pass


