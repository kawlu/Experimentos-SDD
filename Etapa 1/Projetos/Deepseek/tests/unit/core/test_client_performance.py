"""Overhead local do cliente (SC-001)."""

from __future__ import annotations

import time

import httpx

from gitwrapper import ResourceType, SearchQuery


def test_client_overhead_is_negligible(respx_mock, client, fixtures) -> None:
    respx_mock.get("/search/repositories").mock(
        return_value=httpx.Response(200, json=fixtures("repositories.json"))
    )
    query = SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=5)
    client.search(query)

    start = time.perf_counter()
    for _ in range(20):
        client.search(query)
    elapsed = time.perf_counter() - start

    assert elapsed / 20 < 0.05
