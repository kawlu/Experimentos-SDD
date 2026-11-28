"""Mapeamento exceção do núcleo → ``error_code`` + HTTP status."""

from __future__ import annotations

from typing import Any

from gitwrapper import (
    AuthenticationError,
    CommunicationError,
    GitWrapperError,
    InvalidCredentialsError,
    InvalidResponseError,
    PermissionDeniedError,
    RateLimitError,
    ResourceNotFoundError,
    SearchSyntaxError,
    ServiceUnavailableError,
    TimeoutError,
    ValidationError,
)

ERROR_MAP: list[tuple[type[GitWrapperError], str, int]] = [
    (InvalidCredentialsError, "invalid_credentials", 401),
    (AuthenticationError, "authentication_required", 401),
    (SearchSyntaxError, "search_syntax_error", 400),
    (ValidationError, "validation_error", 400),
    (PermissionDeniedError, "permission_denied", 403),
    (RateLimitError, "rate_limit_exceeded", 429),
    (ResourceNotFoundError, "not_found", 404),
    (ServiceUnavailableError, "service_unavailable", 503),
    (TimeoutError, "timeout", 504),
    (CommunicationError, "communication_error", 502),
    (InvalidResponseError, "invalid_response", 502),
]

DEFAULT_MESSAGES = {
    "validation_error": "The search parameters are invalid.",
    "search_syntax_error": "GitHub rejected the search syntax.",
    "authentication_required": "Authentication is required for this search.",
    "invalid_credentials": "The provided GitHub credentials are invalid.",
    "permission_denied": "Permission denied by GitHub.",
    "rate_limit_exceeded": "GitHub rate limit exceeded.",
    "not_found": "The requested resource was not found.",
    "service_unavailable": "GitHub is temporarily unavailable.",
    "communication_error": "Could not communicate with GitHub.",
    "timeout": "The request to GitHub timed out.",
    "invalid_response": "GitHub returned an unexpected response.",
    "invalid_parameter": "A request parameter is malformed.",
    "invalid_resource": "Unknown resource type.",
}


def _details(exc: GitWrapperError) -> dict[str, Any]:
    details: dict[str, Any] = {}
    if isinstance(exc, RateLimitError):
        if exc.retry_after is not None:
            details["retry_after"] = exc.retry_after
        if exc.reset_at is not None:
            details["reset_at"] = exc.reset_at.isoformat()
    if isinstance(exc, ValidationError):
        details["field"] = exc.field
        if exc.allowed:
            details["allowed"] = list(exc.allowed)
    if isinstance(exc, InvalidResponseError) and exc.missing_fields:
        details["missing_fields"] = list(exc.missing_fields)
    return details


def error_response(error_code: str, status: int, details: dict[str, Any] | None = None) -> tuple[dict[str, Any], int]:
    payload: dict[str, Any] = {
        "error_code": error_code,
        "message": DEFAULT_MESSAGES.get(error_code, "Unexpected error."),
    }
    if details:
        payload["details"] = details
    return payload, status


def map_exception(exc: GitWrapperError) -> tuple[dict[str, Any], int]:
    """Traduz uma exceção do núcleo em ``(payload, http_status)``."""
    for exc_type, code, status in ERROR_MAP:
        if isinstance(exc, exc_type):
            return error_response(code, status, _details(exc))
    return error_response("communication_error", 502)
