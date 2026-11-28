from gitwrapper.exceptions import RateLimitError
from gitwrapper.models.query import SearchCategory
from gitwrapper.models.responses import SearchResult
from web.app import create_app


class MockClient:
    def __init__(self, error=None):
        self.error = error

    def search(self, query):
        if self.error:
            raise self.error
        return SearchResult(
            items=[],
            total_count=12,
            incomplete_results=True,
            page=query.page,
            per_page=query.per_page,
        )


def test_index_and_locale_defaults():
    app = create_app(MockClient())
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200
    assert b'data-theme="dark"' in response.data
    assert b"pt-BR" in response.data


def test_search_caps_web_page_size_and_navigation_limit():
    app = create_app(MockClient())
    app.config["GITHUB_SEARCH_NAVIGATION_LIMIT"] = 7
    response = app.test_client().post("/api/search", json={
        "term": "python",
        "category": "repositories",
        "page": 1,
        "per_page": 100,
    })
    assert response.status_code == 200
    data = response.get_json()
    assert data["per_page"] == 5
    assert data["last_navigable_item"] == 7
    assert data["incomplete_results"] is True


def test_normalized_rate_limit_error():
    app = create_app(MockClient(RateLimitError("sensitive detail")))
    response = app.test_client().post("/api/search", json={
        "term": "python", "category": "users", "page": 1, "per_page": 5,
    })
    assert response.get_json() == {"error": "rate_limit"}


def test_whitespace_and_category_validation():
    app = create_app(MockClient())
    client = app.test_client()
    assert client.post("/api/search", json={"term": "   "}).status_code == 400
    assert client.post("/api/search", json={"term": "x", "category": "unknown"}).status_code == 400
