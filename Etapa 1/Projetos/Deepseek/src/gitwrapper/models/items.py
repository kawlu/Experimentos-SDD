"""Itens tipados por recurso de pesquisa."""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import HttpUrl

from gitwrapper.enums import ResourceType
from gitwrapper.exceptions import InvalidResponseError
from gitwrapper.models.result import SearchItem


def _require(payload: dict[str, Any], *fields: str) -> None:
    missing = [field for field in fields if payload.get(field) in (None, "")]
    if missing:
        raise InvalidResponseError(
            "GitHub response is missing required fields.",
            missing_fields=missing,
        )


def _repository_full_name(payload: dict[str, Any]) -> str:
    repository = payload.get("repository")
    if isinstance(repository, dict) and repository.get("full_name"):
        return str(repository["full_name"])
    repository_url = payload.get("repository_url")
    if isinstance(repository_url, str) and "/repos/" in repository_url:
        return repository_url.split("/repos/", 1)[1]
    raise InvalidResponseError(
        "GitHub response is missing required fields.",
        missing_fields=["repository.full_name"],
    )


class RepositoryItem(SearchItem):
    full_name: str
    description: str | None = None
    stars: int = 0
    forks: int = 0
    language: str | None = None
    updated_at: datetime | None = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "RepositoryItem":
        _require(payload, "id", "full_name", "html_url")
        return cls(
            id=str(payload["id"]),
            title=str(payload["full_name"]),
            url=payload["html_url"],
            kind=ResourceType.REPOSITORIES,
            full_name=str(payload["full_name"]),
            description=payload.get("description"),
            stars=int(payload.get("stargazers_count") or 0),
            forks=int(payload.get("forks_count") or 0),
            language=payload.get("language"),
            updated_at=payload.get("updated_at"),
        )


class CodeItem(SearchItem):
    file_name: str
    path: str
    repository_full_name: str
    html_url: HttpUrl

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "CodeItem":
        _require(payload, "name", "path", "html_url")
        return cls(
            id=str(payload.get("sha") or payload.get("path")),
            title=str(payload["name"]),
            url=payload["html_url"],
            kind=ResourceType.CODE,
            file_name=str(payload["name"]),
            path=str(payload["path"]),
            repository_full_name=_repository_full_name(payload),
            html_url=payload["html_url"],
        )


class CommitItem(SearchItem):
    message: str
    repository_full_name: str
    sha: str
    author_login: str | None = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "CommitItem":
        _require(payload, "sha", "html_url")
        commit = payload.get("commit") or {}
        raw_message = commit.get("message")
        if not raw_message:
            raise InvalidResponseError(
                "GitHub response is missing required fields.",
                missing_fields=["commit.message"],
            )
        author = payload.get("author") or {}
        return cls(
            id=str(payload["sha"]),
            title=str(raw_message).splitlines()[0],
            url=payload["html_url"],
            kind=ResourceType.COMMITS,
            message=str(raw_message).splitlines()[0],
            repository_full_name=_repository_full_name(payload),
            sha=str(payload["sha"]),
            author_login=author.get("login") if isinstance(author, dict) else None,
        )


class IssueItem(SearchItem):
    number: int
    state: str
    repository_full_name: str
    is_pull_request: bool
    labels: list[str] = []

    @classmethod
    def from_payload(
        cls,
        payload: dict[str, Any],
        kind: ResourceType = ResourceType.ISSUES,
    ) -> "IssueItem":
        _require(payload, "number", "title", "html_url", "state")
        labels = [
            str(label.get("name"))
            for label in payload.get("labels") or []
            if isinstance(label, dict) and label.get("name")
        ]
        return cls(
            id=str(payload["number"]),
            title=str(payload["title"]),
            url=payload["html_url"],
            kind=kind,
            number=int(payload["number"]),
            state=str(payload["state"]),
            repository_full_name=_repository_full_name(payload),
            is_pull_request=payload.get("pull_request") is not None,
            labels=labels,
        )


class LabelItem(SearchItem):
    name: str
    description: str | None = None
    color: str | None = None
    repository_full_name: str

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "LabelItem":
        _require(payload, "name", "url")
        return cls(
            id=str(payload.get("node_id") or payload.get("id") or payload["name"]),
            title=str(payload["name"]),
            url=payload["url"],
            kind=ResourceType.LABELS,
            name=str(payload["name"]),
            description=payload.get("description"),
            color=payload.get("color"),
            repository_full_name=_repository_full_name(payload),
        )


class TopicItem(SearchItem):
    name: str
    description: str | None = None
    display_name: str | None = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "TopicItem":
        _require(payload, "name")
        name = str(payload["name"])
        return cls(
            id=name,
            title=name,
            url=f"https://github.com/topics/{name}",
            kind=ResourceType.TOPICS,
            name=name,
            description=payload.get("description"),
            display_name=payload.get("display_name"),
        )


class UserItem(SearchItem):
    login: str
    avatar_url: HttpUrl | None = None
    profile_url: HttpUrl
    type: str | None = None

    @classmethod
    def from_payload(cls, payload: dict[str, Any]) -> "UserItem":
        _require(payload, "login", "html_url")
        return cls(
            id=str(payload.get("id") or payload["login"]),
            title=str(payload["login"]),
            url=payload["html_url"],
            kind=ResourceType.USERS,
            login=str(payload["login"]),
            avatar_url=payload.get("avatar_url"),
            profile_url=payload["html_url"],
            type=payload.get("type"),
        )
