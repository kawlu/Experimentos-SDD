"""Mapeamento HTTP/transporte → exceções semânticas."""

from __future__ import annotations

from datetime import timezone

import httpx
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
from gitwrapper.http.error_mapper import map_response_error, map_transport_error, parse_json


def _response(status: int, body: dict | None = None, headers: dict[str, str] | None = None) -> httpx.Response:
    return httpx.Response(
        status,
        json=body if body is not None else {"message": "error"},
        headers=headers or {},
        request=httpx.Request("GET", "https://api.github.test/search/repositories"),
    )


def test_401_without_credentials() -> None:
    error = map_response_error(_response(401), has_credentials=False)
    assert isinstance(error, AuthenticationError)
    assert not isinstance(error, InvalidCredentialsError)
    assert error.status_code == 401


def test_401_with_credentials() -> None:
    error = map_response_error(_response(401), has_credentials=True)
    assert isinstance(error, InvalidCredentialsError)
    assert error.status_code == 401


def test_403_rate_limit() -> None:
    error = map_response_error(
        _response(403, headers={"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1700000000", "Retry-After": "60"}),
        has_credentials=False,
    )
    assert isinstance(error, RateLimitError)
    assert error.retry_after == 60
    assert error.reset_at is not None
    assert error.reset_at.tzinfo == timezone.utc


def test_403_without_rate_limit() -> None:
    error = map_response_error(_response(403, headers={"X-RateLimit-Remaining": "42"}), has_credentials=False)
    assert isinstance(error, PermissionDeniedError)


def test_404() -> None:
    assert isinstance(map_response_error(_response(404), has_credentials=False), ResourceNotFoundError)


def test_422_syntax() -> None:
    error = map_response_error(_response(422, {"message": "Invalid search syntax"}), has_credentials=False)
    assert isinstance(error, SearchSyntaxError)
    assert error.status_code == 422


def test_422_generic() -> None:
    error = map_response_error(_response(422, {"message": "Validation Failed"}), has_credentials=False)
    assert isinstance(error, ValidationError)
    assert error.status_code == 422


def test_429() -> None:
    error = map_response_error(_response(429, headers={"Retry-After": "30"}), has_credentials=False)
    assert isinstance(error, RateLimitError)
    assert error.retry_after == 30


@pytest.mark.parametrize("status", [500, 502, 503])
def test_5xx(status: int) -> None:
    error = map_response_error(_response(status), has_credentials=False)
    assert isinstance(error, ServiceUnavailableError)
    assert error.status_code == status


def test_timeout_exception() -> None:
    error = map_transport_error(httpx.ReadTimeout("boom"))
    assert isinstance(error, TimeoutError)
    assert not isinstance(error, CommunicationError)


def test_connect_error() -> None:
    error = map_transport_error(httpx.ConnectError("boom"))
    assert isinstance(error, CommunicationError)
    assert not isinstance(error, TimeoutError)


def test_invalid_json() -> None:
    response = httpx.Response(
        200,
        content=b"not json",
        request=httpx.Request("GET", "https://api.github.test/search/repositories"),
    )
    with pytest.raises(InvalidResponseError):
        parse_json(response)


def test_message_does_not_leak_token() -> None:
    error = map_response_error(_response(401, {"message": "Bad credentials"}), has_credentials=True)
    assert "token" not in str(error).lower()
