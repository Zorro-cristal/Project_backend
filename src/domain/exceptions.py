from dataclasses import dataclass
from typing import Optional


class DomainException(Exception):
    """Base exception for all domain-specific errors."""
    message: str

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class EntityNotFoundException(DomainException):
    """Raised when a requested entity does not exist in the system."""
    pass

class BusinessRuleViolationException(DomainException):
    """Raised when an action violates a business rule."""
    pass

class ValidationErrorException(DomainException):
    """Raised when input data is invalid for the domain context."""
    pass

class UnauthorizedActionException(DomainException):
    """Raised when a user attempts an action they are not permitted to perform."""
    pass
