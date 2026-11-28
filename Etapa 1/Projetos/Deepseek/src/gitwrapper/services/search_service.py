"""Orquestração de uma pesquisa: validação → HTTP → mapeamento de erro → parsing."""

from __future__ import annotations

from typing import Any

import httpx

from gitwrapper.exceptions import InvalidResponseError, ValidationError
from gitwrapper.http.error_mapper import map_response_error, map_transport_error, parse_json
from gitwrapper.models.query import SearchQuery
from gitwrapper.models.result import SearchItem, SearchResult
from gitwrapper.services.resource_specs import get_spec


def validate_sort(query: SearchQuery) -> None:
    """Garante que ``sort`` pertence ao conjunto permitido do recurso."""
    if query.sort is None:
        return
    spec = get_spec(query.resource)
    if query.sort not in spec.sorts:
        raise ValidationError(
            f"Sort option '{query.sort.value}' is not supported for {query.resource.value}.",
            field="sort",
            allowed=[option.value for option in spec.sorts],
        )


def build_params(query: SearchQuery) -> dict[str, Any]:
    spec = get_spec(query.resource)
    term = query.term
    if spec.qualifier:
        term = f"{term} {spec.qualifier}"
    params: dict[str, Any] = {
        "q": term,
        "page": query.page,
        "per_page": query.per_page,
        "order": query.order.value,
    }
    if query.sort is not None:
        params["sort"] = query.sort.value
    return params


def execute_search(
    client: httpx.Client,
    query: SearchQuery,
    *,
    has_credentials: bool,
) -> SearchResult[SearchItem]:
    """Executa a pesquisa e devolve ``SearchResult`` tipado."""
    validate_sort(query)
    spec = get_spec(query.resource)
    params = build_params(query)

    try:
        response = client.get(spec.endpoint, params=params)
    except httpx.HTTPError as exc:
        raise map_transport_error(exc) from None

    if response.status_code >= 400:
        raise map_response_error(response, has_credentials=has_credentials) from None

    payload = parse_json(response)
    raw_items = payload.get("items")
    if raw_items is None:
        raise InvalidResponseError(
            "GitHub response is missing required fields.",
            missing_fields=["items"],
        )
    if not isinstance(raw_items, list):
        raise InvalidResponseError("GitHub returned an unexpected JSON payload.")

    items = [spec.parser(item) for item in raw_items[: query.per_page] if isinstance(item, dict)]
    total = payload.get("total_count")
    if total is None:
        raise InvalidResponseError(
            "GitHub response is missing required fields.",
            missing_fields=["total_count"],
        )

    return SearchResult[SearchItem](
        total=int(total),
        incomplete=bool(payload.get("incomplete_results", False)),
        items=items,
        resource=query.resource,
        page=query.page,
        per_page=query.per_page,
    )
