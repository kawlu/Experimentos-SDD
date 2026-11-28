"""Autenticação e configuração."""

from __future__ import annotations

import httpx

from gitwrapper import GitHubSearchClient, Settings
from tests.conftest import TEST_BASE_URL


def test_settings_defaults() -> None:
    settings = Settings.from_env({})
    assert settings.token is None
    assert settings.timeout == 10.0
    assert settings.base_url == "https://api.github.com"
    assert settings.user_agent == "gitwrapper/1.0"


def test_settings_from_env() -> None:
    settings = Settings.from_env(
        {
            "GITHUB_TOKEN": "abc",
            "GITWRAPPER_TIMEOUT": "3.5",
            "GITWRAPPER_BASE_URL": "https://example.test",
            "GITWRAPPER_USER_AGENT": "custom/2.0",
        }
    )
    assert settings.token == "abc"
    assert settings.timeout == 3.5
    assert settings.base_url == "https://example.test"
    assert settings.user_agent == "custom/2.0"


def test_explicit_token_overrides_env(monkeypatch) -> None:
    monkeypatch.setenv("GITHUB_TOKEN", "from-env")
    client = GitHubSearchClient(token="explicit", base_url=TEST_BASE_URL)
    try:
        assert client.settings.token == "explicit"
    finally:
        client.close()


def test_env_token_used_when_not_explicit(monkeypatch) -> None:
    monkeypatch.setenv("GITHUB_TOKEN", "from-env")
    client = GitHubSearchClient(base_url=TEST_BASE_URL)
    try:
        assert client.settings.token == "from-env"
    finally:
        client.close()


def test_public_query_without_token(respx_mock, client, fixtures) -> None:
    respx_mock.get("/search/repositories").mock(
        return_value=httpx.Response(200, json=fixtures("repositories.json"))
    )
    assert client.search_repositories("httpx").total == 1234


def test_default_timeout_is_ten_seconds() -> None:
    client = GitHubSearchClient(base_url=TEST_BASE_URL)
    try:
        assert client.settings.timeout == 10.0
    finally:
        client.close()


def test_repr_hides_token() -> None:
    settings = Settings(token="super-secret")
    assert "super-secret" not in repr(settings)
