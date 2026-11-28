"""Validação de ``SearchQuery``."""

from __future__ import annotations

import pytest

from gitwrapper import ResourceType, SearchQuery, SortOption, SortOrder, ValidationError


def test_term_is_stripped() -> None:
    query = SearchQuery(term="  httpx  ", resource=ResourceType.REPOSITORIES)
    assert query.term == "httpx"


@pytest.mark.parametrize("term", ["", "   ", "\n\t "])
def test_empty_term_is_rejected(term: str) -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term=term, resource=ResourceType.REPOSITORIES)
    assert excinfo.value.field == "term"


def test_term_longer_than_256_is_rejected() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="a" * 257, resource=ResourceType.REPOSITORIES)
    assert excinfo.value.field == "term"


def test_term_with_256_characters_is_accepted() -> None:
    assert len(SearchQuery(term="a" * 256, resource=ResourceType.CODE).term) == 256


def test_defaults() -> None:
    query = SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES)
    assert query.page == 1
    assert query.per_page == 30
    assert query.order is SortOrder.DESC
    assert query.sort is None


@pytest.mark.parametrize("page", [0, -1])
def test_page_below_one_is_rejected(page: int) -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=page)
    assert excinfo.value.field == "page"


@pytest.mark.parametrize("per_page", [0, 101, -5])
def test_per_page_out_of_range_is_rejected(per_page: int) -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=per_page)
    assert excinfo.value.field == "per_page"


def test_page_times_per_page_above_1000_is_rejected() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=11, per_page=100)
    assert excinfo.value.field == "page"


def test_page_times_per_page_equal_1000_is_accepted() -> None:
    assert SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=10, per_page=100).page == 10


def test_unknown_sort_is_rejected_with_allowed_values() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, sort="bogus")
    assert excinfo.value.field == "sort"
    assert excinfo.value.allowed


def test_unknown_order_is_rejected() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, order="sideways")
    assert excinfo.value.field == "order"


def test_sort_and_order_accept_strings() -> None:
    query = SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, sort="stars", order="asc")
    assert query.sort is SortOption.STARS
    assert query.order is SortOrder.ASC
