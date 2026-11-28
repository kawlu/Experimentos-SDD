"""Limites de paginação."""

from __future__ import annotations

import httpx
import pytest

from gitwrapper import ResourceType, SearchQuery, ValidationError


def test_page_beyond_1000_results_is_rejected() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=101, per_page=10)
    assert excinfo.value.field == "page"


def test_last_accessible_page_is_accepted() -> None:
    assert SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=100, per_page=10).page == 100


def test_items_never_exceed_per_page(respx_mock, client, fixtures) -> None:
    payload = fixtures("repositories.json")
    payload["items"] = payload["items"] * 3
    respx_mock.get("/search/repositories").mock(return_value=httpx.Response(200, json=payload))
    result = client.search_repositories("httpx", per_page=2)
    assert len(result.items) <= result.per_page


def test_total_is_not_truncated(respx_mock, client, fixtures) -> None:
    payload = fixtures("repositories.json")
    payload["total_count"] = 5000
    respx_mock.get("/search/repositories").mock(return_value=httpx.Response(200, json=payload))
    assert client.search_repositories("httpx").total == 5000
