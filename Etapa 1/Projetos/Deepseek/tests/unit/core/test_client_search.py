"""Cliente: métodos por recurso, headers, close/context manager."""

from __future__ import annotations

import httpx
import pytest

from gitwrapper import (
    GitHubSearchClient,
    ResourceType,
    SearchQuery,
    Settings,
    ValidationError,
)
from tests.conftest import TEST_BASE_URL


def _route(respx_mock, endpoint: str, fixture: str, fixtures):
    return respx_mock.get(endpoint).mock(return_value=httpx.Response(200, json=fixtures(fixture)))


@pytest.mark.parametrize(
    ("method", "endpoint", "fixture", "item_type"),
    [
        ("search_repositories", "/search/repositories", "repositories.json", "RepositoryItem"),
        ("search_code", "/search/code", "code.json", "CodeItem"),
        ("search_commits", "/search/commits", "commits.json", "CommitItem"),
        ("search_issues", "/search/issues", "issues.json", "IssueItem"),
        ("search_pull_requests", "/search/issues", "pull_requests.json", "IssueItem"),
        ("search_labels", "/search/labels", "labels.json", "LabelItem"),
        ("search_topics", "/search/topics", "topics.json", "TopicItem"),
        ("search_users", "/search/users", "users.json", "UserItem"),
    ],
)
def test_each_resource_method(respx_mock, client, fixtures, method, endpoint, fixture, item_type) -> None:
    route = _route(respx_mock, endpoint, fixture, fixtures)
    result = getattr(client, method)("httpx", per_page=5)
    assert route.called
    assert result.items
    assert type(result.items[0]).__name__ == item_type
    assert result.per_page == 5


def test_generic_search(respx_mock, client, fixtures) -> None:
    _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    result = client.search(SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=5))
    assert result.total == 1234
    assert result.incomplete is False
    assert result.resource is ResourceType.REPOSITORIES


def test_pull_requests_adds_is_pr(respx_mock, client, fixtures) -> None:
    route = _route(respx_mock, "/search/issues", "pull_requests.json", fixtures)
    client.search_pull_requests("httpx")
    assert route.calls[0].request.url.params["q"] == "httpx is:pr"


def test_query_parameters_are_sent(respx_mock, client, fixtures) -> None:
    route = _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    client.search_repositories("httpx", page=2, per_page=10, sort="stars", order="asc")
    params = route.calls[0].request.url.params
    assert params["page"] == "2"
    assert params["per_page"] == "10"
    assert params["sort"] == "stars"
    assert params["order"] == "asc"


def test_authorization_header_when_token_present(respx_mock, fixtures) -> None:
    route = _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    settings = Settings(token="secret-token", base_url=TEST_BASE_URL)
    with GitHubSearchClient(settings=settings) as client:
        client.search_repositories("httpx")
    assert route.calls[0].request.headers["Authorization"] == "Bearer secret-token"


def test_no_authorization_header_without_token(respx_mock, client, fixtures) -> None:
    route = _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    client.search_repositories("httpx")
    assert "Authorization" not in route.calls[0].request.headers


def test_user_agent_header(respx_mock, client, fixtures) -> None:
    route = _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    client.search_repositories("httpx")
    assert route.calls[0].request.headers["User-Agent"] == "gitwrapper-test/1.0"


def test_incompatible_sort_raises_before_http(respx_mock, client) -> None:
    route = respx_mock.get("/search/code").mock(return_value=httpx.Response(200, json={}))
    with pytest.raises(ValidationError) as excinfo:
        client.search_code("httpx", sort="stars")
    assert excinfo.value.field == "sort"
    assert not route.called


def test_close_releases_client(settings) -> None:
    client = GitHubSearchClient(settings=settings)
    client.close()
    assert client._client.is_closed


def test_context_manager_closes(settings) -> None:
    with GitHubSearchClient(settings=settings) as client:
        inner = client._client
    assert inner.is_closed
