"""Serializadores de apresentação."""

from __future__ import annotations

from gitwrapper import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    ResourceType,
    SearchResult,
    TopicItem,
    UserItem,
)
from gitwrapper_web.serializers import serialize_result, total_pages


def _wrap(item, resource: ResourceType) -> SearchResult:
    return SearchResult(total=1, incomplete=False, items=[item], resource=resource, page=1, per_page=5)


def test_total_pages_rules() -> None:
    assert total_pages(0) == 0
    assert total_pages(1) == 1
    assert total_pages(5) == 1
    assert total_pages(6) == 2
    assert total_pages(1000) == 200
    assert total_pages(5000) == 200


def test_repository_view() -> None:
    item = RepositoryItem(
        id="1",
        title="encode/httpx",
        url="https://github.com/encode/httpx",
        kind=ResourceType.REPOSITORIES,
        full_name="encode/httpx",
        description="HTTP client",
        stars=13000,
        forks=900,
        language="Python",
    )
    view = serialize_result(_wrap(item, ResourceType.REPOSITORIES))["items"][0]
    assert view["subtitle"] == "encode/httpx"
    assert view["meta"] == ["stars: 13000", "forks: 900", "language: Python"]
    assert view["state"] is None
    assert view["avatar_url"] is None


def test_repository_view_without_language() -> None:
    item = RepositoryItem(
        id="1",
        title="a/b",
        url="https://github.com/a/b",
        kind=ResourceType.REPOSITORIES,
        full_name="a/b",
    )
    view = serialize_result(_wrap(item, ResourceType.REPOSITORIES))["items"][0]
    assert view["meta"] == ["stars: 0", "forks: 0"]
    assert view["description"] is None


def test_code_view() -> None:
    item = CodeItem(
        id="abc",
        title="client.py",
        url="https://github.com/encode/httpx/blob/master/httpx/_client.py",
        kind=ResourceType.CODE,
        file_name="client.py",
        path="httpx/_client.py",
        repository_full_name="encode/httpx",
        html_url="https://github.com/encode/httpx/blob/master/httpx/_client.py",
    )
    view = serialize_result(_wrap(item, ResourceType.CODE))["items"][0]
    assert view["subtitle"] == "encode/httpx/httpx/_client.py"


def test_commit_view() -> None:
    item = CommitItem(
        id="deadbeef",
        title="Fix timeout",
        url="https://github.com/encode/httpx/commit/deadbeef",
        kind=ResourceType.COMMITS,
        message="Fix timeout",
        repository_full_name="encode/httpx",
        sha="deadbeef",
        author_login="tomchristie",
    )
    view = serialize_result(_wrap(item, ResourceType.COMMITS))["items"][0]
    assert view["description"] == "Fix timeout"
    assert view["meta"] == ["author: tomchristie"]


def test_issue_view() -> None:
    item = IssueItem(
        id="10",
        title="Timeout bug",
        url="https://github.com/encode/httpx/issues/10",
        kind=ResourceType.ISSUES,
        number=10,
        state="open",
        repository_full_name="encode/httpx",
        is_pull_request=False,
        labels=["bug"],
    )
    view = serialize_result(_wrap(item, ResourceType.ISSUES))["items"][0]
    assert view["state"] == "open"
    assert view["subtitle"] == "encode/httpx#10"
    assert view["meta"] == ["bug"]


def test_label_view() -> None:
    item = LabelItem(
        id="1",
        title="bug",
        url="https://api.github.com/repos/encode/httpx/labels/bug",
        kind=ResourceType.LABELS,
        name="bug",
        description="Something is broken",
        color="d73a4a",
        repository_full_name="encode/httpx",
    )
    view = serialize_result(_wrap(item, ResourceType.LABELS))["items"][0]
    assert view["description"] == "Something is broken"
    assert view["meta"] == ["color: d73a4a"]


def test_topic_view() -> None:
    item = TopicItem(
        id="python",
        title="python",
        url="https://github.com/topics/python",
        kind=ResourceType.TOPICS,
        name="python",
        description="Python language",
        display_name="Python",
    )
    view = serialize_result(_wrap(item, ResourceType.TOPICS))["items"][0]
    assert view["subtitle"] == "Python"


def test_user_view_with_avatar() -> None:
    item = UserItem(
        id="1",
        title="octocat",
        url="https://github.com/octocat",
        kind=ResourceType.USERS,
        login="octocat",
        avatar_url="https://avatars.githubusercontent.com/u/1?v=4",
        profile_url="https://github.com/octocat",
        type="User",
    )
    view = serialize_result(_wrap(item, ResourceType.USERS))["items"][0]
    assert view["avatar_url"] == "https://avatars.githubusercontent.com/u/1?v=4"
    assert view["meta"] == ["User"]


def test_user_view_without_avatar() -> None:
    item = UserItem(
        id="2",
        title="github",
        url="https://github.com/github",
        kind=ResourceType.USERS,
        login="github",
        avatar_url=None,
        profile_url="https://github.com/github",
        type=None,
    )
    view = serialize_result(_wrap(item, ResourceType.USERS))["items"][0]
    assert view["avatar_url"] is None
    assert view["meta"] == []
