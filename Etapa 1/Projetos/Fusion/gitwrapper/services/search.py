from gitwrapper.models.query import SearchQuery
from gitwrapper.models.responses import SearchResult
from gitwrapper.services.mappers import map_search_response
from gitwrapper.transport.http import GitHubHTTPTransport


ENDPOINTS = {
    "repositories": "/search/repositories",
    "code": "/search/code",
    "commits": "/search/commits",
    "issues_pull_requests": "/search/issues",
    "labels": "/search/labels",
    "topics": "/search/topics",
    "users": "/search/users",
}


def execute_search(
    transport: GitHubHTTPTransport,
    query: SearchQuery,
) -> SearchResult:
    params = {"q": query.term, "page": query.page, "per_page": query.per_page}
    if query.sort is not None:
        params["sort"] = query.sort
    if query.direction is not None:
        params["order"] = query.direction
    payload = transport.get(ENDPOINTS[query.category.value], params)
    return map_search_response(payload, query.category, query.page, query.per_page)
