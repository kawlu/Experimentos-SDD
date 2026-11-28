from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_shell_contract_and_controls():
    html = (ROOT / "web/templates/index.html").read_text(encoding="utf-8")
    assert 'id="language-select"' in html
    assert 'id="theme-toggle"' in html
    assert 'id="clear-button"' in html
    assert 'id="previous-page"' in html
    assert 'id="next-page"' in html
    assert '<option value="repositories"' in html


def test_javascript_race_clear_and_pagination_guards():
    js = (ROOT / "web/static/js/app.js").read_text(encoding="utf-8")
    assert "requestId" in js
    assert "clearResults" in js
    assert "requestId !== state.requestId" in js
    assert "state.page * 5" in js
    assert "per_page: 5" in js


def test_theme_language_and_responsive_contract():
    css = (ROOT / "web/static/css/styles.css").read_text(encoding="utf-8")
    js = (ROOT / "web/static/js/app.js").read_text(encoding="utf-8")
    assert ":root[data-theme=\"light\"]" in css
    assert "@media (max-width: 640px)" in css
    assert 'state.theme === "dark"' in js
    assert 'state.language = event.target.value' in js
