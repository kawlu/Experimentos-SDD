"""Contrato do JSON de ``/api/search``."""

from __future__ import annotations

import pytest

from gitwrapper import RateLimitError, ResourceType, SearchResult
from gitwrapper.models.items import RepositoryItem

SUCCESS_KEYS = {"total", "incomplete", "page", "per_page", "total_pages", "resource", "items"}
ITEM_KEYS = {"id", "title", "url", "kind", "subtitle", "description", "meta", "state", "avatar_url"}


class FakeClient:
    def __init__(self, result=None, error=None) -> None:
        self.result = result
        self.error = error

    def search(self, query):
        if self.error is not None:
            raise self.error
        return self.result


def _result() -> SearchResult:
    item = RepositoryItem(
        id="123456",
        title="encode/httpx",
        url="https://github.com/encode/httpx",
        kind=ResourceType.REPOSITORIES,
        full_name="encode/httpx",
        description="A next generation HTTP client for Python.",
        stars=13000,
        forks=900,
        language="Python",
    )
    return SearchResult(
        total=1234,
        incomplete=False,
        items=[item],
        resource=ResourceType.REPOSITORIES,
        page=1,
        per_page=5,
    )


def test_success_shape(app, web_client) -> None:
    app.config["GITWRAPPER_CLIENT"] = FakeClient(result=_result())
    body = web_client.get("/api/search?q=httpx").get_json()
    assert set(body) == SUCCESS_KEYS
    assert set(body["items"][0]) == ITEM_KEYS
    assert body["per_page"] == 5
    assert body["total_pages"] == 200


def test_error_shape(app, web_client) -> None:
    app.config["GITWRAPPER_CLIENT"] = FakeClient(error=RateLimitError("limit", retry_after=60, status_code=403))
    response = web_client.get("/api/search?q=httpx")
    body = response.get_json()
    assert response.status_code == 429
    assert set(body) <= {"error_code", "message", "details"}
    assert body["error_code"] == "rate_limit_exceeded"
    assert body["details"] == {"retry_after": 60}


@pytest.mark.parametrize("path", ["/api/search?q=httpx&type=bogus", "/api/search?q=httpx&page=x"])
def test_web_level_errors_shape(app, web_client, path) -> None:
    app.config["GITWRAPPER_CLIENT"] = FakeClient(result=_result())
    body = web_client.get(path).get_json()
    assert set(body) == {"error_code", "message"}
