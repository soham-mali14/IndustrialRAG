"""Industrial domain services."""

from .error_codes import (
    ErrorCodeRecord,
    ErrorCodeNotFoundError,
    ErrorCodeService,
    default_error_codes,
)

__all__ = [
    "ErrorCodeRecord",
    "ErrorCodeNotFoundError",
    "ErrorCodeService",
    "default_error_codes",
]
