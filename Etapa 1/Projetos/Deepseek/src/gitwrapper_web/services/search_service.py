"""Único ponto de import do núcleo na camada web."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from gitwrapper import (
    GitHubSearchClient,
    ResourceType,
    SearchQuery,
    SearchResult,
    SortOption,
    SortOrder,
)

PER_PAGE = 5


@dataclass(frozen=True)
class SearchRequestParams:
    """Parâmetros já convertidos da query string de ``/api/search``."""

    term: str
    resource: ResourceType
    page: int = 1
    sort: str | None = None
    order: str | None = None


def build_query(params: SearchRequestParams) -> SearchQuery:
    """Converte parâmetros da web em ``SearchQuery`` com ``per_page=5``."""
    options: dict[str, Any] = {"page": params.page, "per_page": PER_PAGE}
    if params.sort:
        options["sort"] = SortOption(params.sort)
    if params.order:
        options["order"] = SortOrder(params.order)
    return SearchQuery(term=params.term, resource=params.resource, **options)


def run_search(params: SearchRequestParams, client: GitHubSearchClient | None = None) -> SearchResult:
    """Executa a pesquisa delegando toda validação de domínio ao núcleo."""
    query = build_query(params)
    if client is not None:
        return client.search(query)
    with GitHubSearchClient() as owned_client:
        return owned_client.search(query)
