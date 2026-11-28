"""Fixtures compartilhadas dos testes (100% offline)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator

import pytest
import respx

from gitwrapper import GitHubSearchClient, Settings

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "github"
TEST_BASE_URL = "https://api.github.test"


def load_fixture(name: str) -> Any:
    """Carrega um payload JSON de ``tests/fixtures/github``."""
    return json.loads((FIXTURES_DIR / name).read_text(encoding="utf-8"))


@pytest.fixture
def fixtures() -> Any:
    return load_fixture


@pytest.fixture
def settings() -> Settings:
    return Settings(token=None, timeout=10.0, base_url=TEST_BASE_URL, user_agent="gitwrapper-test/1.0")


@pytest.fixture
def respx_mock() -> Iterator[respx.MockRouter]:
    with respx.mock(base_url=TEST_BASE_URL, assert_all_called=False) as router:
        yield router


@pytest.fixture
def client(settings: Settings) -> Iterator[GitHubSearchClient]:
    with GitHubSearchClient(settings=settings) as search_client:
        yield search_client


@pytest.fixture
def app():
    from gitwrapper_web import create_app

    application = create_app()
    application.config.update(TESTING=True)
    return application


@pytest.fixture
def web_client(app):
    return app.test_client()
