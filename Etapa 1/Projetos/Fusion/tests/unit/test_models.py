import pytest
from pydantic import ValidationError as PydanticValidationError

from gitwrapper.models.query import SearchCategory, SearchQuery, SessionPreferences


def test_whitespace_term_is_rejected():
    with pytest.raises(PydanticValidationError):
        SearchQuery(term="   ")


@pytest.mark.parametrize("page", [0, -1])
def test_invalid_page(page):
    with pytest.raises(PydanticValidationError):
        SearchQuery(term="python", page=page)


@pytest.mark.parametrize("per_page", [0, 101])
def test_invalid_per_page(per_page):
    with pytest.raises(PydanticValidationError):
        SearchQuery(term="python", per_page=per_page)


def test_incompatible_sort_and_direction():
    with pytest.raises(PydanticValidationError):
        SearchQuery(term="python", category=SearchCategory.code, sort="stars")
    with pytest.raises(PydanticValidationError):
        SearchQuery(term="python", direction="asc")


def test_session_preferences_defaults_and_values():
    prefs = SessionPreferences()
    assert prefs.language == "pt-BR"
    assert prefs.theme == "dark"
