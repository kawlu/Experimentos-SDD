"""Rota ``/api/search``."""

from __future__ import annotations

import pytest

from gitwrapper import (
    AuthenticationError,
    InvalidCredentialsError,
    RateLimitError,
    ResourceType,
    SearchResult,
    ValidationError,
)
from gitwrapper.models.items import RepositoryItem


def _result(total: int = 1, items: int = 1, page: int = 1) -> SearchResult:
    entries = [
        RepositoryItem(
            id=str(index),
            title=f"encode/httpx-{index}",
            url="https://github.com/encode/httpx",
            kind=ResourceType.REPOSITORIES,
            full_name=f"encode/httpx-{index}",
            description="A next generation HTTP client for Python.",
            stars=13000,
            forks=900,
            language="Python",
        )
        for index in range(items)
    ]
    return SearchResult(
        total=total,
        incomplete=False,
        items=entries,
        resource=ResourceType.REPOSITORIES,
        page=page,
        per_page=5,
    )


class FakeClient:
    def __init__(self, result=None, error=None) -> None:
        self.result = result
        self.error = error
        self.queries = []

    def search(self, query):
        self.queries.append(query)
        if self.error is not None:
            raise self.error
        return self.result


@pytest.fixture
def fake_client(app):
    def install(result=None, error=None) -> FakeClient:
        client = FakeClient(result=result, error=error)
        app.config["GITWRAPPER_CLIENT"] = client
        return client

    return install


def test_success_payload(web_client, fake_client) -> None:
    fake_client(result=_result(total=1234))
    response = web_client.get("/api/search?q=httpx")
    assert response.status_code == 200
    body = response.get_json()
    assert body["total"] == 1234
    assert body["per_page"] == 5
    assert body["total_pages"] == 200
    assert body["resource"] == "repositories"
    assert body["items"][0]["title"] == "encode/httpx-0"
    assert response.headers["Content-Type"] == "application/json; charset=utf-8"
    assert response.headers["Cache-Control"] == "no-store"


def test_default_type_is_repositories(web_client, fake_client) -> None:
    client = fake_client(result=_result())
    web_client.get("/api/search?q=httpx")
    assert client.queries[0].resource is ResourceType.REPOSITORIES


def test_per_page_is_always_five(web_client, fake_client) -> None:
    client = fake_client(result=_result())
    web_client.get("/api/search?q=httpx&per_page=50")
    assert client.queries[0].per_page == 5


def test_invalid_page_returns_invalid_parameter(web_client, fake_client) -> None:
    fake_client(result=_result())
    response = web_client.get("/api/search?q=httpx&page=abc")
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "invalid_parameter"


def test_unknown_type_returns_invalid_resource(web_client, fake_client) -> None:
    fake_client(result=_result())
    response = web_client.get("/api/search?q=httpx&type=bogus")
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "invalid_resource"


def test_invalid_credentials_maps_to_401(web_client, fake_client) -> None:
    fake_client(error=InvalidCredentialsError("Bad credentials", status_code=401))
    response = web_client.get("/api/search?q=httpx")
    assert response.status_code == 401
    assert response.get_json()["error_code"] == "invalid_credentials"


def test_authentication_required_maps_to_401(web_client, fake_client) -> None:
    fake_client(error=AuthenticationError("Requires authentication", status_code=401))
    response = web_client.get("/api/search?q=httpx")
    assert response.status_code == 401
    assert response.get_json()["error_code"] == "authentication_required"


def test_rate_limit_maps_to_429(web_client, fake_client) -> None:
    fake_client(error=RateLimitError("API rate limit exceeded", retry_after=60, status_code=403))
    response = web_client.get("/api/search?q=httpx")
    assert response.status_code == 429
    body = response.get_json()
    assert body["error_code"] == "rate_limit_exceeded"
    assert body["details"]["retry_after"] == 60


def test_validation_error_maps_to_400(web_client, fake_client) -> None:
    fake_client(error=ValidationError("Search term must not be empty.", field="term"))
    response = web_client.get("/api/search?q=")
    assert response.status_code == 400
    body = response.get_json()
    assert body["error_code"] == "validation_error"
    assert body["details"]["field"] == "term"


@pytest.mark.parametrize(
    ("total", "expected"),
    [(0, 0), (5, 1), (6, 2), (5000, 200)],
)
def test_total_pages(web_client, fake_client, total, expected) -> None:
    fake_client(result=_result(total=total, items=0))
    body = web_client.get("/api/search?q=httpx").get_json()
    assert body["total_pages"] == expected


def test_page_beyond_limit_returns_validation_error(web_client, fake_client) -> None:
    fake_client(error=ValidationError("page * per_page must not exceed 1000.", field="page"))
    response = web_client.get("/api/search?q=httpx&page=201")
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "validation_error"
