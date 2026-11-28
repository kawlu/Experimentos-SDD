import pytest

from gitwrapper.exceptions import InvalidResponseError
from gitwrapper.services.mappers import map_search_response
from gitwrapper.models.query import SearchCategory


@pytest.mark.parametrize("payload", [
    {},
    {"items": "bad", "total_count": 1, "incomplete_results": False},
    {"items": [], "total_count": "many", "incomplete_results": False},
])
def test_malformed_payload(payload):
    with pytest.raises(InvalidResponseError):
        map_search_response(payload, SearchCategory.repositories, 1, 5)


def test_missing_required_repository_field():
    payload = {
        "items": [{"id": 1, "html_url": "https://example.com"}],
        "total_count": 1,
        "incomplete_results": False,
    }
    with pytest.raises(InvalidResponseError):
        map_search_response(payload, SearchCategory.repositories, 1, 5)
