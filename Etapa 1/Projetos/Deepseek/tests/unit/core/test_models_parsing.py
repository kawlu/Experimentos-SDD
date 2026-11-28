"""Parsing dos itens por recurso."""

from __future__ import annotations

import pytest

from gitwrapper import (
    CodeItem,
    CommitItem,
    InvalidResponseError,
    IssueItem,
    LabelItem,
    RepositoryItem,
    ResourceType,
    TopicItem,
    UserItem,
)


def test_repository_item(fixtures) -> None:
    payload = fixtures("repositories.json")["items"][0]
    item = RepositoryItem.from_payload(payload)
    assert item.id == "123456"
    assert item.title == "encode/httpx"
    assert item.stars == 13000
    assert item.kind is ResourceType.REPOSITORIES


def test_repository_optional_fields_null(fixtures) -> None:
    payload = fixtures("repositories.json")["items"][1]
    item = RepositoryItem.from_payload(payload)
    assert item.description is None
    assert item.updated_at is None


def test_code_item(fixtures) -> None:
    item = CodeItem.from_payload(fixtures("code.json")["items"][0])
    assert item.file_name == "client.py"
    assert item.repository_full_name == "encode/httpx"


def test_commit_item_uses_first_line(fixtures) -> None:
    item = CommitItem.from_payload(fixtures("commits.json")["items"][0])
    assert item.message == "Fix timeout handling"
    assert item.author_login == "tomchristie"


def test_issue_item(fixtures) -> None:
    item = IssueItem.from_payload(fixtures("issues.json")["items"][0])
    assert item.number == 10
    assert item.is_pull_request is False
    assert item.labels == ["bug", "help wanted"]
    assert item.repository_full_name == "encode/httpx"


def test_pull_request_item(fixtures) -> None:
    item = IssueItem.from_payload(fixtures("pull_requests.json")["items"][0], kind=ResourceType.PULL_REQUESTS)
    assert item.is_pull_request is True
    assert item.kind is ResourceType.PULL_REQUESTS


def test_label_item(fixtures) -> None:
    item = LabelItem.from_payload(fixtures("labels.json")["items"][0])
    assert item.name == "bug"
    assert item.repository_full_name == "encode/httpx"


def test_topic_item(fixtures) -> None:
    item = TopicItem.from_payload(fixtures("topics.json")["items"][0])
    assert item.name == "python"
    assert str(item.url) == "https://github.com/topics/python"


def test_user_item(fixtures) -> None:
    item = UserItem.from_payload(fixtures("users.json")["items"][0])
    assert item.login == "octocat"
    assert item.avatar_url is not None


def test_user_item_without_avatar(fixtures) -> None:
    item = UserItem.from_payload(fixtures("users.json")["items"][1])
    assert item.avatar_url is None


@pytest.mark.parametrize(
    ("parser", "payload"),
    [
        (RepositoryItem.from_payload, {"id": 1, "html_url": "https://github.com/a/b"}),
        (CodeItem.from_payload, {"name": "a.py", "path": "a.py", "html_url": "https://github.com/a/b"}),
        (CommitItem.from_payload, {"sha": "x", "html_url": "https://github.com/a/b"}),
        (IssueItem.from_payload, {"number": 1, "title": "t", "html_url": "https://github.com/a/b"}),
        (LabelItem.from_payload, {"name": "bug", "url": "https://api.github.com/repos/a/b/labels/bug"}),
        (TopicItem.from_payload, {}),
        (UserItem.from_payload, {"login": "x"}),
    ],
)
def test_missing_required_fields_raise(parser, payload) -> None:
    with pytest.raises(InvalidResponseError) as excinfo:
        parser(payload)
    assert excinfo.value.missing_fields
