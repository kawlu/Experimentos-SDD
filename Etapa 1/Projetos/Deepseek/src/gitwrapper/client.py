"""Fachada síncrona do núcleo."""

from __future__ import annotations

from typing import Any

import httpx

from gitwrapper.config import Settings
from gitwrapper.enums import ResourceType, SortOption, SortOrder
from gitwrapper.http.transport import build_client
from gitwrapper.models.items import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    TopicItem,
    UserItem,
)
from gitwrapper.models.query import SearchQuery
from gitwrapper.models.result import SearchItem, SearchResult
from gitwrapper.services.search_service import execute_search


class GitHubSearchClient:
    """Cliente de pesquisa da GitHub REST API (módulo Search)."""

    def __init__(
        self,
        *,
        token: str | None = None,
        timeout: float | None = None,
        base_url: str | None = None,
        user_agent: str | None = None,
        settings: Settings | None = None,
    ) -> None:
        base = settings or Settings.from_env()
        overrides: dict[str, Any] = {}
        if token is not None:
            overrides["token"] = token
        if timeout is not None:
            overrides["timeout"] = timeout
        if base_url is not None:
            overrides["base_url"] = base_url
        if user_agent is not None:
            overrides["user_agent"] = user_agent
        self._settings = base.model_copy(update=overrides) if overrides else base
        self._client: httpx.Client = build_client(self._settings)

    @property
    def settings(self) -> Settings:
        return self._settings

    def search(self, query: SearchQuery) -> SearchResult[SearchItem]:
        return execute_search(
            self._client,
            query,
            has_credentials=bool(self._settings.token),
        )

    def _search(
        self,
        resource: ResourceType,
        term: str,
        options: dict[str, Any],
    ) -> SearchResult[SearchItem]:
        query = SearchQuery(term=term, resource=resource, **options)
        return self.search(query)

    def search_repositories(self, term: str, **options: Any) -> SearchResult[RepositoryItem]:
        return self._search(ResourceType.REPOSITORIES, term, options)  # type: ignore[return-value]

    def search_code(self, term: str, **options: Any) -> SearchResult[CodeItem]:
        return self._search(ResourceType.CODE, term, options)  # type: ignore[return-value]

    def search_commits(self, term: str, **options: Any) -> SearchResult[CommitItem]:
        return self._search(ResourceType.COMMITS, term, options)  # type: ignore[return-value]

    def search_issues(self, term: str, **options: Any) -> SearchResult[IssueItem]:
        return self._search(ResourceType.ISSUES, term, options)  # type: ignore[return-value]

    def search_pull_requests(self, term: str, **options: Any) -> SearchResult[IssueItem]:
        return self._search(ResourceType.PULL_REQUESTS, term, options)  # type: ignore[return-value]

    def search_labels(self, term: str, **options: Any) -> SearchResult[LabelItem]:
        return self._search(ResourceType.LABELS, term, options)  # type: ignore[return-value]

    def search_topics(self, term: str, **options: Any) -> SearchResult[TopicItem]:
        return self._search(ResourceType.TOPICS, term, options)  # type: ignore[return-value]

    def search_users(self, term: str, **options: Any) -> SearchResult[UserItem]:
        return self._search(ResourceType.USERS, term, options)  # type: ignore[return-value]

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> "GitHubSearchClient":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


__all__ = ["GitHubSearchClient", "SortOption", "SortOrder"]
