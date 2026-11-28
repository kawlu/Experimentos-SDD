"""Rota da página."""

from __future__ import annotations


def test_index_returns_html(web_client) -> None:
    response = web_client.get("/")
    assert response.status_code == 200
    assert response.mimetype == "text/html"


def test_index_contains_form_and_controls(web_client) -> None:
    html = web_client.get("/").get_data(as_text=True)
    for marker in ('id="search-form"', 'id="resource"', 'id="language"', 'id="theme-toggle"', 'id="results"'):
        assert marker in html
