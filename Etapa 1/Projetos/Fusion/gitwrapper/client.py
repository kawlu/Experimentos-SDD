from os import environ
from pydantic import ValidationError as PydanticValidationError

from gitwrapper.exceptions import ValidationError
from gitwrapper.models.query import SearchCategory, SearchQuery
from gitwrapper.models.responses import SearchResult
from gitwrapper.services.search import execute_search
from gitwrapper.transport.http import GitHubHTTPTransport


class GitWrapperClient:
    def __init__(
        self,
        transport: GitHubHTTPTransport | None = None,
        token: str | None = None,
        timeout: float = 10.0,
    ) -> None:
        if transport is None:
            transport = GitHubHTTPTransport(token=token, timeout=timeout)
        self.transport = transport

    def _query(self, query: SearchQuery | None = None, **kwargs) -> SearchQuery:
        if query is not None:
            if kwargs:
                raise ValidationError("Pass either a SearchQuery or keyword arguments, not both")
            return query
        try:
            return SearchQuery(**kwargs)
        except PydanticValidationError as exc:
            raise ValidationError("Invalid search parameters") from exc

    def search(
        self,
        query: SearchQuery | None = None,
        *,
        term: str | None = None,
        category: str | SearchCategory = SearchCategory.repositories,
        page: int = 1,
        per_page: int = 30,
        sort: str | None = None,
        direction: str | None = None,
    ) -> SearchResult:
        if query is not None:
            return execute_search(self.transport, query)
        if term is None:
            raise ValidationError("A search term is required")
        return execute_search(
            self.transport,
            self._query(
                term=term,
                category=category,
                page=page,
                per_page=per_page,
                sort=sort,
                direction=direction,
            ),
        )

    def search_repositories(self, query: SearchQuery) -> SearchResult:
        if query.category != SearchCategory.repositories:
            query = query.model_copy(update={"category": SearchCategory.repositories})
        return execute_search(self.transport, query)

    def search_code(self, query: SearchQuery) -> SearchResult:
        return execute_search(self.transport, query.model_copy(update={"category": SearchCategory.code}))

    def search_commits(self, query: SearchQuery) -> SearchResult:
        return execute_search(self.transport, query.model_copy(update={"category": SearchCategory.commits}))

    def search_issues_and_pull_requests(self, query: SearchQuery) -> SearchResult:
        return execute_search(
            self.transport,
            query.model_copy(update={"category": SearchCategory.issues_pull_requests}),
        )

    def search_labels(self, query: SearchQuery) -> SearchResult:
        return execute_search(self.transport, query.model_copy(update={"category": SearchCategory.labels}))

    def search_topics(self, query: SearchQuery) -> SearchResult:
        return execute_search(self.transport, query.model_copy(update={"category": SearchCategory.topics}))

    def search_users(self, query: SearchQuery) -> SearchResult:
        return execute_search(self.transport, query.model_copy(update={"category": SearchCategory.users}))
