import httpx

from gitwrapper.client import GitWrapperClient
from gitwrapper.models.query import SearchCategory, SearchQuery
from gitwrapper.transport.http import GitHubHTTPTransport


def repository_payload():
    return {
        "total_count": 1,
        "incomplete_results": False,
        "items": [{
            "id": 1,
            "full_name": "octo/repo",
            "description": None,
            "html_url": "https://github.com/octo/repo",
            "stargazers_count": 42,
        }],
    }


def mock_payload(category):
    if category == SearchCategory.repositories:
        return repository_payload()
    if category == SearchCategory.code:
        return {"total_count": 1, "incomplete_results": False, "items": [{
            "name": "main.py", "path": "src/main.py", "sha": "abc",
            "html_url": "https://github.com/o/r/src/main.py",
            "repository": {"full_name": "o/r"},
        }]}
    if category == SearchCategory.commits:
        return {"total_count": 1, "incomplete_results": False, "items": [{
            "sha": "abc", "html_url": "https://github.com/o/r/commit/abc",
            "commit": {"message": "Fix bug"}, "repository": {"full_name": "o/r"},
        }]}
    if category == SearchCategory.issues_pull_requests:
        return {"total_count": 1, "incomplete_results": False, "items": [{
            "id": 7, "number": 3, "title": "Bug", "state": "open",
            "html_url": "https://github.com/o/r/issues/3",
            "repository_url": "https://api.github.com/repos/o/r",
        }]}
    if category == SearchCategory.labels:
        return {"total_count": 1, "incomplete_results": False, "items": [{
            "id": 8, "name": "bug", "description": "A bug", "html_url": "https://github.com/o/r/labels/bug",
            "repository_url": "https://api.github.com/repos/o/r",
        }]}
    if category == SearchCategory.topics:
        return {"total_count": 1, "incomplete_results": False, "items": [{
            "name": "python", "display_name": "Python", "short_description": "Language",
            "html_url": "https://github.com/topics/python",
        }]}
    return {"total_count": 1, "incomplete_results": False, "items": [{
        "id": 9, "login": "octocat", "avatar_url": None,
        "html_url": "https://github.com/octocat",
    }]}


def test_all_categories_and_metadata():
    def handler(request):
        path = str(request.url)
        category = SearchCategory.repositories
        if "/search/code" in path:
            category = SearchCategory.code
        elif "/search/commits" in path:
            category = SearchCategory.commits
        elif "/search/issues" in path:
            category = SearchCategory.issues_pull_requests
        elif "/search/labels" in path:
            category = SearchCategory.labels
        elif "/search/topics" in path:
            category = SearchCategory.topics
        elif "/search/users" in path:
            category = SearchCategory.users
        return httpx.Response(200, json=mock_payload(category))

    transport = GitHubHTTPTransport(
        token=None,
        client=httpx.Client(
            base_url="https://api.github.com",
            transport=httpx.MockTransport(handler),
        ),
    )
    client = GitWrapperClient(transport=transport)
    category_paths = {
        SearchCategory.repositories: "/search/repositories",
        SearchCategory.code: "/search/code",
        SearchCategory.commits: "/search/commits",
        SearchCategory.issues_pull_requests: "/search/issues",
        SearchCategory.labels: "/search/labels",
        SearchCategory.topics: "/search/topics",
        SearchCategory.users: "/search/users",
    }
    for category, path in category_paths.items():
        result = client.search(SearchQuery(term="python", category=category, page=1, per_page=5))
        assert result.total_count == 1
        assert result.incomplete_results is False
        assert len(result.items) == 1
