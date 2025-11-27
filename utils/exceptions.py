"""
Custom exceptions for EHR Server.
"""


class EHRException(Exception):
    """Base exception for EHR operations."""
    pass


class EHRConnectionError(EHRException):
    """Exception raised when EHR connection fails."""
    pass


class EHRAuthenticationError(EHRException):
    """Exception raised when EHR authentication fails."""
    pass


class EHRNotFoundError(EHRException):
    """Exception raised when EHR resource is not found."""
    pass


class EHRValidationError(EHRException):
    """Exception raised when EHR data validation fails."""
    pass

