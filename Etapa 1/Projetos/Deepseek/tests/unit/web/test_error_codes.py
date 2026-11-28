"""Mapeamento exceção → error_code/HTTP."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from gitwrapper import (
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
from gitwrapper_web.error_codes import map_exception


@pytest.mark.parametrize(
    ("exc", "code", "status"),
    [
        (ValidationError("bad", field="term"), "validation_error", 400),
        (SearchSyntaxError("bad syntax", status_code=422), "search_syntax_error", 400),
        (AuthenticationError("auth", status_code=401), "authentication_required", 401),
        (InvalidCredentialsError("bad creds", status_code=401), "invalid_credentials", 401),
        (PermissionDeniedError("denied", status_code=403), "permission_denied", 403),
        (RateLimitError("limit", status_code=403), "rate_limit_exceeded", 429),
        (ResourceNotFoundError("missing", status_code=404), "not_found", 404),
        (ServiceUnavailableError("down", status_code=503), "service_unavailable", 503),
        (CommunicationError("net"), "communication_error", 502),
        (TimeoutError("slow"), "timeout", 504),
        (InvalidResponseError("bad json"), "invalid_response", 502),
    ],
)
def test_mapping(exc, code, status) -> None:
    payload, http_status = map_exception(exc)
    assert payload["error_code"] == code
    assert http_status == status
    assert payload["message"]


def test_rate_limit_details() -> None:
    exc = RateLimitError(
        "limit",
        retry_after=60,
        reset_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        status_code=429,
    )
    payload, _ = map_exception(exc)
    assert payload["details"]["retry_after"] == 60
    assert payload["details"]["reset_at"].startswith("2026-01-01")


def test_validation_details() -> None:
    payload, _ = map_exception(ValidationError("bad", field="sort", allowed=["stars"]))
    assert payload["details"] == {"field": "sort", "allowed": ["stars"]}


def test_invalid_response_details() -> None:
    payload, _ = map_exception(InvalidResponseError("bad", missing_fields=["items"]))
    assert payload["details"]["missing_fields"] == ["items"]


def test_message_never_leaks_internals() -> None:
    payload, _ = map_exception(InvalidCredentialsError("Bad credentials", status_code=401))
    assert "token" not in payload["message"].lower()
    assert "traceback" not in payload["message"].lower()
