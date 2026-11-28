"""Contrato da API pública da biblioteca."""

from __future__ import annotations

import httpx
import pytest

import gitwrapper
from gitwrapper import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    ResourceType,
    SearchQuery,
    SearchResult,
    TopicItem,
    UserItem,
)

EXPECTED_EXPORTS = {
    "GitHubSearchClient",
    "Settings",
    "ResourceType",
    "SortOption",
    "SortOrder",
    "SearchQuery",
    "SearchResult",
    "SearchItem",
    "RepositoryItem",
    "CodeItem",
    "CommitItem",
    "IssueItem",
    "LabelItem",
    "TopicItem",
    "UserItem",
    "GitWrapperError",
    "ValidationError",
    "SearchSyntaxError",
    "AuthenticationError",
    "InvalidCredentialsError",
    "PermissionDeniedError",
    "RateLimitError",
    "ResourceNotFoundError",
    "ServiceUnavailableError",
    "CommunicationError",
    "TimeoutError",
    "InvalidResponseError",
}


def test_public_surface_matches_contract() -> None:
    assert set(gitwrapper.__all__) == EXPECTED_EXPORTS
    for name in EXPECTED_EXPORTS:
        assert hasattr(gitwrapper, name)


def test_search_result_shape(respx_mock, client, fixtures) -> None:
    respx_mock.get("/search/repositories").mock(
        return_value=httpx.Response(200, json=fixtures("repositories.json"))
    )
    result = client.search(SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=5))
    assert isinstance(result, SearchResult)
    assert set(result.model_dump()) == {"total", "incomplete", "items", "resource", "page", "per_page"}
    assert result.total >= 0
    assert len(result.items) <= result.per_page


def test_search_result_is_frozen(respx_mock, client, fixtures) -> None:
    respx_mock.get("/search/repositories").mock(
        return_value=httpx.Response(200, json=fixtures("repositories.json"))
    )
    result = client.search_repositories("httpx")
    with pytest.raises(Exception):
        result.total = 1  # type: ignore[misc]


@pytest.mark.parametrize(
    ("method", "endpoint", "fixture", "item_cls", "required"),
    [
        ("search_repositories", "/search/repositories", "repositories.json", RepositoryItem, {"full_name"}),
        ("search_code", "/search/code", "code.json", CodeItem, {"file_name", "path", "repository_full_name"}),
        ("search_commits", "/search/commits", "commits.json", CommitItem, {"message", "sha"}),
        ("search_issues", "/search/issues", "issues.json", IssueItem, {"number", "state", "is_pull_request"}),
        ("search_labels", "/search/labels", "labels.json", LabelItem, {"name", "repository_full_name"}),
        ("search_topics", "/search/topics", "topics.json", TopicItem, {"name"}),
        ("search_users", "/search/users", "users.json", UserItem, {"login", "profile_url"}),
    ],
)
def test_item_shape_per_resource(respx_mock, client, fixtures, method, endpoint, fixture, item_cls, required) -> None:
    respx_mock.get(endpoint).mock(return_value=httpx.Response(200, json=fixtures(fixture)))
    result = getattr(client, method)("httpx")
    item = result.items[0]
    assert isinstance(item, item_cls)
    dumped = item.model_dump()
    assert {"id", "title", "url", "kind"} <= set(dumped)
    assert required <= set(dumped)
