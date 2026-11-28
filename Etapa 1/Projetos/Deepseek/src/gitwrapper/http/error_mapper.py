"""Mapeamento determinístico de falhas HTTP/transporte para exceções do GitWrapper."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import httpx

from gitwrapper.exceptions import (
    AuthenticationError,
    CommunicationError,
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

_SYNTAX_HINTS = ("syntax", "parse", "invalid search", "unable to parse")


def _safe_message(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        return f"GitHub API returned HTTP {response.status_code}."
    if isinstance(payload, dict):
        message = payload.get("message")
        if isinstance(message, str) and message:
            return message
    return f"GitHub API returned HTTP {response.status_code}."


def _retry_after(response: httpx.Response) -> int | None:
    raw = response.headers.get("Retry-After")
    if raw is None:
        return None
    try:
        return int(float(raw))
    except ValueError:
        return None


def _reset_at(response: httpx.Response) -> datetime | None:
    raw = response.headers.get("X-RateLimit-Reset")
    if raw is None:
        return None
    try:
        return datetime.fromtimestamp(int(float(raw)), tz=timezone.utc)
    except (ValueError, OverflowError, OSError):
        return None


def _rate_limited(response: httpx.Response) -> bool:
    if response.status_code == 429:
        return True
    remaining = response.headers.get("X-RateLimit-Remaining")
    return remaining is not None and remaining.strip() == "0"


def _is_syntax_error(response: httpx.Response) -> bool:
    message = _safe_message(response).lower()
    return any(hint in message for hint in _SYNTAX_HINTS)


def map_response_error(response: httpx.Response, *, has_credentials: bool) -> Exception:
    """Converte uma resposta HTTP de erro em exceção semântica."""
    status = response.status_code
    message = _safe_message(response)

    if status == 401:
        if has_credentials:
            return InvalidCredentialsError(message, status_code=status)
        return AuthenticationError(message, status_code=status)
    if status in (403, 429) and _rate_limited(response):
        return RateLimitError(
            message,
            retry_after=_retry_after(response),
            reset_at=_reset_at(response),
            status_code=status,
        )
    if status == 403:
        return PermissionDeniedError(message, status_code=status)
    if status == 404:
        return ResourceNotFoundError(message, status_code=status)
    if status == 422:
        if _is_syntax_error(response):
            return SearchSyntaxError(message, status_code=status)
        return ValidationError(message, field="q", status_code=status)
    if status >= 500:
        return ServiceUnavailableError(message, status_code=status)
    return CommunicationError(message, status_code=status)


def map_transport_error(exc: httpx.HTTPError) -> Exception:
    """Converte exceções de transporte do httpx em exceções do GitWrapper."""
    if isinstance(exc, httpx.TimeoutException):
        return TimeoutError("The request to GitHub timed out.")
    if isinstance(exc, httpx.TransportError):
        return CommunicationError("Could not communicate with GitHub.")
    return CommunicationError("Could not communicate with GitHub.")


def parse_json(response: httpx.Response) -> dict[str, Any]:
    """Decodifica o corpo JSON, garantindo um objeto."""
    try:
        payload = response.json()
    except ValueError:
        raise InvalidResponseError("GitHub returned an invalid JSON payload.") from None
    if not isinstance(payload, dict):
        raise InvalidResponseError("GitHub returned an unexpected JSON payload.")
    return payload
