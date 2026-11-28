User: /speckit-implement

Copilot: Read skill `speckit-implement`
Completed with input: {"skill":"speckit-implement"}

Requested chat rename
Completed with input: {
  "title": "Implementing GitWrapper search",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force | Select-Object Name; Test-Path .specify\extensions.yml; Test-Path .specify\scripts\powershell\check-prerequisites.ps1

Ran terminal command: & .specify\scripts\powershell\check-prerequisites.ps1 -Json -RequireTasks -IncludeTasks

Read 
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\tasks.md"
}

Read , lines 1 to 200
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\tasks.md",
  "view_range": [
    1,
    200
  ]
}

Read , lines 200 to 400
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\tasks.md",
  "view_range": [
    200,
    400
  ]
}

Ran terminal command: Get-ChildItem specs\001-gitwrapper-search\checklists | Select-Object Name; Get-ChildItem -Force -Recurse -Depth 1 | Select-Object FullName | Format-Table -AutoSize

Ran terminal command: $files = @('specs\001-gitwrapper-search\checklists\api.md','specs\001-gitwrapper-search\checklists\requirements.md'); foreach ($f in $files) { $c = Get-Content $f; $total = ($c | Select-String -Pattern '^\s*- \[[ xX]\]').Count; $checked = ($c | Select-String -Pattern '^\s*- \[[xX]\]').Count; "$f total=$total checked=$checked" }

Read 
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\plan.md"
}

Ask User
Completed with input: {
  "message": "Checklist status before implementation:\n\n| Checklist | Total | Checked | Unchecked | Status |\n|-----------|-------|---------|-----------|--------|\n| api.md | 45 | 0 | 45 | ✗ FAIL |\n| requirements.md | 16 | 16 | 0 | ✓ PASS |\n\n`api.md` is a reviewer-owned requirements-quality checklist with 45 unchecked items. Do you want to proceed with implementation anyway?",
  "requestedSchema": {
    "properties": {
      "proceed": {
        "type": "string",
        "title": "Proceed with implementation?",
        "enum": [
          "yes",
          "no"
        ],
        "default": "yes"
      }
    },
    "required": [
      "proceed"
    ]
  }
}

Read 
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\data-model.md"
}

Read 
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\contracts\\library-api.md"
}

Read 
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\contracts\\web-api.md"
}

Read 
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\contracts\\ui-contract.md"
}

Read 
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\research.md"
}

Read 
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\specs\\001-gitwrapper-search\\quickstart.md"
}

Ran terminal command: Get-ChildItem .specify\memory | Select-Object Name; python --version; py -0p 2>$null

Read 
Completed with input: {
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\.specify\\memory\\constitution.md"
}

Ran terminal command: python -m venv .venv; .\.venv\Scripts\python.exe -m pip install --upgrade pip --quiet; .\.venv\Scripts\python.exe --version

Ran terminal command: $dirs = @('src\gitwrapper\http','src\gitwrapper\models','src\gitwrapper\services','src\gitwrapper_web\routes','src\gitwrapper_web\services','src\gitwrapper_web\templates','src\gitwrapper_web\static\css','src\gitwrapper_web\static\js','tests\unit\core','tests\unit\web','tests\contract','tests\fixtures\github'); foreach ($d in $dirs) { New-Item -ItemType Directory -Force -Path $d | Out-Null }; $inits = @('src\gitwrapper\__init__.py','src\gitwrapper\http\__init__.py','src\gitwrapper\models\__init__.py','src\gitwrapper\services\__init__.py','src\gitwrapper_web\__init__.py','src\gitwrapper_web\routes\__init__.py','src\gitwrapper_web\services\__init__.py','tests\__init__.py','tests\unit\__init__.py','tests\unit\core\__init__.py','tests\unit\web\__init__.py','tests\contract\__init__.py'); foreach ($f in $inits) { if (-not (Test-Path $f)) { New-Item -ItemType File -Path $f | Out-Null } }; Get-ChildItem -Recurse -Directory src,tests | Select-Object FullName

Create 

Create 

Create 

Create 

Ran terminal command: .\.venv\Scripts\python.exe -m pip install -r requirements.txt 2>&1 | Select-Object -Last 15

Create 

Create 

Create 

Create 

Create 

Create 

Edit 

Edit 

Create 

Create 

Create 

Create 

Create 

Create 

"Create File" failed
Completed with input: {
  "file_text": "\"\"\"API pública do núcleo ``gitwrapper``.\"\"\"\n\nfrom gitwrapper.client import GitHubSearchClient\nfrom gitwrapper.config import Settings\nfrom gitwrapper.enums import ResourceType, SortOption, SortOrder\nfrom gitwrapper.exceptions import (\n    AuthenticationError,\n    CommunicationError,\n    GitWrapperError,\n    InvalidCredentialsError,\n    InvalidResponseError,\n    PermissionDeniedError,\n    RateLimitError,\n    ResourceNotFoundError,\n    SearchSyntaxError,\n    ServiceUnavailableError,\n    TimeoutError,\n    ValidationError,\n)\nfrom gitwrapper.models.items import (\n    CodeItem,\n    CommitItem,\n    IssueItem,\n    LabelItem,\n    RepositoryItem,\n    TopicItem,\n    UserItem,\n)\nfrom gitwrapper.models.query import SearchQuery\nfrom gitwrapper.models.result import SearchItem, SearchResult\n\n__all__ = [\n    \"GitHubSearchClient\",\n    \"Settings\",\n    \"ResourceType\",\n    \"SortOption\",\n    \"SortOrder\",\n    \"SearchQuery\",\n    \"SearchResult\",\n    \"SearchItem\",\n    \"RepositoryItem\",\n    \"CodeItem\",\n    \"CommitItem\",\n    \"IssueItem\",\n    \"LabelItem\",\n    \"TopicItem\",\n    \"UserItem\",\n    \"GitWrapperError\",\n    \"ValidationError\",\n    \"SearchSyntaxError\",\n    \"AuthenticationError\",\n    \"InvalidCredentialsError\",\n    \"PermissionDeniedError\",\n    \"RateLimitError\",\n    \"ResourceNotFoundError\",\n    \"ServiceUnavailableError\",\n    \"CommunicationError\",\n    \"TimeoutError\",\n    \"InvalidResponseError\",\n]\n",
  "path": "c:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\src\\gitwrapper\\__init__.py"
}
Tool execution failed: Path already exists

Ran terminal command: Set-Content -Path 'src\gitwrapper\__init__.py' -Value @'
"""API pública do núcleo ``gitwrapper``."""

from gitwrapper.client import GitHubSearchClient
from gitwrapper.config import Settings
from gitwrapper.enums import ResourceType, SortOption, SortOrder
from gitwrapper.exceptions import (
    AuthenticationError,
    CommunicationError,
    GitWrapperError,
    InvalidCredentialsError,
    InvalidResponseError,
    PermissionDeniedError,
    RateLimitError,
    ResourceNotFoundError,
    SearchSyntaxError,
    ServiceUnavailableError,
    TimeoutError,
    ValidationError,
)
from gitwrapper.models.items import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    TopicItem,
    UserItem,
)
from gitwrapper.models.query import SearchQuery
from gitwrapper.models.result import SearchItem, SearchResult

__all__ = [
    "GitHubSearchClient",
    "Settings",
    "ResourceType",
    "SortOption",
    "SortOrder",
    "SearchQuery",
    "SearchResult",
    "SearchItem",
    "RepositoryItem",
    "CodeItem",
    "CommitItem",
    "IssueItem",
    "LabelItem",
    "TopicItem",
    "UserItem",
    "GitWrapperError",
    "ValidationError",
    "SearchSyntaxError",
    "AuthenticationError",
    "InvalidCredentialsError",
    "PermissionDeniedError",
    "RateLimitError",
    "ResourceNotFoundError",
    "ServiceUnavailableError",
    "CommunicationError",
    "TimeoutError",
    "InvalidResponseError",
]
'@ -Encoding utf8; .\.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); import gitwrapper; print(len(gitwrapper.__all__))"

Ran terminal command: @'
import json, pathlib
base = pathlib.Path("tests/fixtures/github")
base.mkdir(parents=True, exist_ok=True)

def write(name, obj):
    (base / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")

write("repositories.json", {
  "total_count": 1234, "incomplete_results": False,
  "items": [
    {"id": 123456, "full_name": "encode/httpx", "html_url": "https://github.com/encode/httpx",
     "description": "A next generation HTTP client for Python.", "stargazers_count": 13000,
     "forks_count": 900, "language": "Python", "updated_at": "2026-11-01T10:00:00Z"},
    {"id": 654321, "full_name": "psf/requests", "html_url": "https://github.com/psf/requests",
     "description": None, "stargazers_count": 52000, "forks_count": 9300,
     "language": "Python", "updated_at": None}
  ]
})

write("code.json", {
  "total_count": 42, "incomplete_results": False,
  "items": [
    {"name": "client.py", "path": "httpx/_client.py", "sha": "abc123",
     "html_url": "https://github.com/encode/httpx/blob/master/httpx/_client.py",
     "repository": {"full_name": "encode/httpx"}}
  ]
})

write("commits.json", {
  "total_count": 7, "incomplete_results": False,
  "items": [
    {"sha": "deadbeef", "html_url": "https://github.com/encode/httpx/commit/deadbeef",
     "commit": {"message": "Fix timeout handling\n\nLonger body."},
     "author": {"login": "tomchristie"},
     "repository": {"full_name": "encode/httpx"}}
  ]
})

write("issues.json", {
  "total_count": 3, "incomplete_results": False,
  "items": [
    {"number": 10, "title": "Timeout bug", "state": "open",
     "html_url": "https://github.com/encode/httpx/issues/10",
     "repository_url": "https://api.github.com/repos/encode/httpx",
     "labels": [{"name": "bug"}, {"name": "help wanted"}]},
    {"number": 11, "title": "Add feature", "state": "closed",
     "html_url": "https://github.com/encode/httpx/pull/11",
     "repository_url": "https://api.github.com/repos/encode/httpx",
     "pull_request": {"url": "https://api.github.com/repos/encode/httpx/pulls/11"},
     "labels": []}
  ]
})

write("pull_requests.json", {
  "total_count": 1, "incomplete_results": False,
  "items": [
    {"number": 11, "title": "Add feature", "state": "closed",
     "html_url": "https://github.com/encode/httpx/pull/11",
     "repository_url": "https://api.github.com/repos/encode/httpx",
     "pull_request": {"url": "https://api.github.com/repos/encode/httpx/pulls/11"},
     "labels": [{"name": "enhancement"}]}
  ]
})

write("labels.json", {
  "total_count": 2, "incomplete_results": False,
  "items": [
    {"id": 1, "node_id": "MDU6TGFiZWwx", "name": "bug", "description": "Something is broken",
     "color": "d73a4a", "url": "https://api.github.com/repos/encode/httpx/labels/bug",
     "repository_url": "https://api.github.com/repos/encode/httpx"}
  ]
})

write("topics.json", {
  "total_count": 1, "incomplete_results": False,
  "items": [
    {"name": "python", "display_name": "Python", "description": "Python language",
     "short_description": "Python"}
  ]
})

write("users.json", {
  "total_count": 2, "incomplete_results": False,
  "items": [
    {"id": 1, "login": "octocat", "html_url": "https://github.com/octocat",
     "avatar_url": "https://avatars.githubusercontent.com/u/1?v=4", "type": "User"},
    {"id": 2, "login": "github", "html_url": "https://github.com/github",
     "avatar_url": None, "type": "Organization"}
  ]
})

write("errors.json", {
  "unauthorized_no_credentials": {"message": "Requires authentication"},
  "unauthorized_invalid_credentials": {"message": "Bad credentials"},
  "forbidden_rate_limit": {"message": "API rate limit exceeded for 1.2.3.4."},
  "forbidden_no_rate_limit": {"message": "Resource not accessible by integration"},
  "not_found": {"message": "Not Found"},
  "unprocessable_syntax": {"message": "Validation Failed", "errors": [{"message": "Invalid search syntax"}]},
  "unprocessable_generic": {"message": "Validation Failed", "errors": [{"message": "page is too large"}]},
  "too_many_requests": {"message": "You have exceeded a secondary rate limit."},
  "server_error": {"message": "Server Error"}
})
print("ok")
'@ | .\.venv\Scripts\python.exe -

Ran terminal command: Set-Content -Path 'tests\conftest.py' -Value @'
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
'@ -Encoding utf8; Set-Content -Path 'tests\unit\core\test_architecture.py' -Value @'
"""Garante a separação de camadas (Princípio I)."""

from __future__ import annotations

import ast
from pathlib import Path

CORE_DIR = Path(__file__).resolve().parents[3] / "src" / "gitwrapper"


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            modules.add(node.module)
    return modules


def test_core_does_not_import_web_or_flask() -> None:
    offenders: list[str] = []
    for path in CORE_DIR.rglob("*.py"):
        for module in _imported_modules(path):
            root = module.split(".")[0]
            if root in {"gitwrapper_web", "flask"}:
                offenders.append(f"{path.name}: {module}")
    assert offenders == []
'@ -Encoding utf8; .\.venv\Scripts\python.exe -m pytest tests/unit/core/test_architecture.py -q --no-cov 2>&1 | Select-Object -Last 5

Ran terminal command: Set-Content -Path 'tests\unit\core\test_query_validation.py' -Value @'
"""Validação de ``SearchQuery``."""

from __future__ import annotations

import pytest

from gitwrapper import ResourceType, SearchQuery, SortOption, SortOrder, ValidationError


def test_term_is_stripped() -> None:
    query = SearchQuery(term="  httpx  ", resource=ResourceType.REPOSITORIES)
    assert query.term == "httpx"


@pytest.mark.parametrize("term", ["", "   ", "\n\t "])
def test_empty_term_is_rejected(term: str) -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term=term, resource=ResourceType.REPOSITORIES)
    assert excinfo.value.field == "term"


def test_term_longer_than_256_is_rejected() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="a" * 257, resource=ResourceType.REPOSITORIES)
    assert excinfo.value.field == "term"


def test_term_with_256_characters_is_accepted() -> None:
    assert len(SearchQuery(term="a" * 256, resource=ResourceType.CODE).term) == 256


def test_defaults() -> None:
    query = SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES)
    assert query.page == 1
    assert query.per_page == 30
    assert query.order is SortOrder.DESC
    assert query.sort is None


@pytest.mark.parametrize("page", [0, -1])
def test_page_below_one_is_rejected(page: int) -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=page)
    assert excinfo.value.field == "page"


@pytest.mark.parametrize("per_page", [0, 101, -5])
def test_per_page_out_of_range_is_rejected(per_page: int) -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=per_page)
    assert excinfo.value.field == "per_page"


def test_page_times_per_page_above_1000_is_rejected() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=11, per_page=100)
    assert excinfo.value.field == "page"


def test_page_times_per_page_equal_1000_is_accepted() -> None:
    assert SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=10, per_page=100).page == 10


def test_unknown_sort_is_rejected_with_allowed_values() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, sort="bogus")
    assert excinfo.value.field == "sort"
    assert excinfo.value.allowed


def test_unknown_order_is_rejected() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, order="sideways")
    assert excinfo.value.field == "order"


def test_sort_and_order_accept_strings() -> None:
    query = SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, sort="stars", order="asc")
    assert query.sort is SortOption.STARS
    assert query.order is SortOrder.ASC
'@ -Encoding utf8; Set-Content -Path 'tests\unit\core\test_resource_specs.py' -Value @'
"""Metadados por recurso."""

from __future__ import annotations

import pytest

from gitwrapper import ResourceType, SortOption
from gitwrapper.services.resource_specs import RESOURCE_SPECS, get_spec


@pytest.mark.parametrize(
    ("resource", "endpoint"),
    [
        (ResourceType.REPOSITORIES, "/search/repositories"),
        (ResourceType.CODE, "/search/code"),
        (ResourceType.COMMITS, "/search/commits"),
        (ResourceType.ISSUES, "/search/issues"),
        (ResourceType.PULL_REQUESTS, "/search/issues"),
        (ResourceType.LABELS, "/search/labels"),
        (ResourceType.TOPICS, "/search/topics"),
        (ResourceType.USERS, "/search/users"),
    ],
)
def test_endpoints(resource: ResourceType, endpoint: str) -> None:
    assert get_spec(resource).endpoint == endpoint


def test_all_resources_have_specs() -> None:
    assert set(RESOURCE_SPECS) == set(ResourceType)


def test_repository_sorts() -> None:
    assert set(get_spec(ResourceType.REPOSITORIES).sorts) == {
        SortOption.STARS,
        SortOption.FORKS,
        SortOption.HELP_WANTED_ISSUES,
        SortOption.UPDATED,
    }


def test_code_only_supports_indexed() -> None:
    assert get_spec(ResourceType.CODE).sorts == (SortOption.INDEXED,)


def test_pull_requests_use_is_pr_qualifier() -> None:
    spec = get_spec(ResourceType.PULL_REQUESTS)
    assert spec.qualifier == "is:pr"
    assert spec.sorts == get_spec(ResourceType.ISSUES).sorts


def test_users_sorts() -> None:
    assert set(get_spec(ResourceType.USERS).sorts) == {
        SortOption.FOLLOWERS,
        SortOption.REPOSITORIES,
        SortOption.JOINED,
    }
'@ -Encoding utf8; .\.venv\Scripts\python.exe -m pytest tests/unit/core/test_query_validation.py tests/unit/core/test_resource_specs.py -q --no-cov 2>&1 | Select-Object -Last 15

Ran terminal command: Set-Content -Path 'tests\unit\core\test_error_mapper.py' -Value @'
"""Mapeamento HTTP/transporte → exceções semânticas."""

from __future__ import annotations

from datetime import timezone

import httpx
import pytest

from gitwrapper import (
    AuthenticationError,
    CommunicationError,
    InvalidCredentialsError,
    InvalidResponseError,
    PermissionDeniedError,
    RateLimitError,
    ResourceNotFoundError,
    SearchSyntaxError,
    ServiceUnavailableError,
    TimeoutError,
    ValidationError,
)
from gitwrapper.http.error_mapper import map_response_error, map_transport_error, parse_json


def _response(status: int, body: dict | None = None, headers: dict[str, str] | None = None) -> httpx.Response:
    return httpx.Response(
        status,
        json=body if body is not None else {"message": "error"},
        headers=headers or {},
        request=httpx.Request("GET", "https://api.github.test/search/repositories"),
    )


def test_401_without_credentials() -> None:
    error = map_response_error(_response(401), has_credentials=False)
    assert isinstance(error, AuthenticationError)
    assert not isinstance(error, InvalidCredentialsError)
    assert error.status_code == 401


def test_401_with_credentials() -> None:
    error = map_response_error(_response(401), has_credentials=True)
    assert isinstance(error, InvalidCredentialsError)
    assert error.status_code == 401


def test_403_rate_limit() -> None:
    error = map_response_error(
        _response(403, headers={"X-RateLimit-Remaining": "0", "X-RateLimit-Reset": "1700000000", "Retry-After": "60"}),
        has_credentials=False,
    )
    assert isinstance(error, RateLimitError)
    assert error.retry_after == 60
    assert error.reset_at is not None
    assert error.reset_at.tzinfo == timezone.utc


def test_403_without_rate_limit() -> None:
    error = map_response_error(_response(403, headers={"X-RateLimit-Remaining": "42"}), has_credentials=False)
    assert isinstance(error, PermissionDeniedError)


def test_404() -> None:
    assert isinstance(map_response_error(_response(404), has_credentials=False), ResourceNotFoundError)


def test_422_syntax() -> None:
    error = map_response_error(_response(422, {"message": "Invalid search syntax"}), has_credentials=False)
    assert isinstance(error, SearchSyntaxError)
    assert error.status_code == 422


def test_422_generic() -> None:
    error = map_response_error(_response(422, {"message": "Validation Failed"}), has_credentials=False)
    assert isinstance(error, ValidationError)
    assert error.status_code == 422


def test_429() -> None:
    error = map_response_error(_response(429, headers={"Retry-After": "30"}), has_credentials=False)
    assert isinstance(error, RateLimitError)
    assert error.retry_after == 30


@pytest.mark.parametrize("status", [500, 502, 503])
def test_5xx(status: int) -> None:
    error = map_response_error(_response(status), has_credentials=False)
    assert isinstance(error, ServiceUnavailableError)
    assert error.status_code == status


def test_timeout_exception() -> None:
    error = map_transport_error(httpx.ReadTimeout("boom"))
    assert isinstance(error, TimeoutError)
    assert not isinstance(error, CommunicationError)


def test_connect_error() -> None:
    error = map_transport_error(httpx.ConnectError("boom"))
    assert isinstance(error, CommunicationError)
    assert not isinstance(error, TimeoutError)


def test_invalid_json() -> None:
    response = httpx.Response(
        200,
        content=b"not json",
        request=httpx.Request("GET", "https://api.github.test/search/repositories"),
    )
    with pytest.raises(InvalidResponseError):
        parse_json(response)


def test_message_does_not_leak_token() -> None:
    error = map_response_error(_response(401, {"message": "Bad credentials"}), has_credentials=True)
    assert "token" not in str(error).lower()
'@ -Encoding utf8; Set-Content -Path 'tests\unit\core\test_models_parsing.py' -Value @'
"""Parsing dos itens por recurso."""

from __future__ import annotations

import pytest

from gitwrapper import (
    CodeItem,
    CommitItem,
    InvalidResponseError,
    IssueItem,
    LabelItem,
    RepositoryItem,
    ResourceType,
    TopicItem,
    UserItem,
)


def test_repository_item(fixtures) -> None:
    payload = fixtures("repositories.json")["items"][0]
    item = RepositoryItem.from_payload(payload)
    assert item.id == "123456"
    assert item.title == "encode/httpx"
    assert item.stars == 13000
    assert item.kind is ResourceType.REPOSITORIES


def test_repository_optional_fields_null(fixtures) -> None:
    payload = fixtures("repositories.json")["items"][1]
    item = RepositoryItem.from_payload(payload)
    assert item.description is None
    assert item.updated_at is None


def test_code_item(fixtures) -> None:
    item = CodeItem.from_payload(fixtures("code.json")["items"][0])
    assert item.file_name == "client.py"
    assert item.repository_full_name == "encode/httpx"


def test_commit_item_uses_first_line(fixtures) -> None:
    item = CommitItem.from_payload(fixtures("commits.json")["items"][0])
    assert item.message == "Fix timeout handling"
    assert item.author_login == "tomchristie"


def test_issue_item(fixtures) -> None:
    item = IssueItem.from_payload(fixtures("issues.json")["items"][0])
    assert item.number == 10
    assert item.is_pull_request is False
    assert item.labels == ["bug", "help wanted"]
    assert item.repository_full_name == "encode/httpx"


def test_pull_request_item(fixtures) -> None:
    item = IssueItem.from_payload(fixtures("pull_requests.json")["items"][0], kind=ResourceType.PULL_REQUESTS)
    assert item.is_pull_request is True
    assert item.kind is ResourceType.PULL_REQUESTS


def test_label_item(fixtures) -> None:
    item = LabelItem.from_payload(fixtures("labels.json")["items"][0])
    assert item.name == "bug"
    assert item.repository_full_name == "encode/httpx"


def test_topic_item(fixtures) -> None:
    item = TopicItem.from_payload(fixtures("topics.json")["items"][0])
    assert item.name == "python"
    assert str(item.url) == "https://github.com/topics/python"


def test_user_item(fixtures) -> None:
    item = UserItem.from_payload(fixtures("users.json")["items"][0])
    assert item.login == "octocat"
    assert item.avatar_url is not None


def test_user_item_without_avatar(fixtures) -> None:
    item = UserItem.from_payload(fixtures("users.json")["items"][1])
    assert item.avatar_url is None


@pytest.mark.parametrize(
    ("parser", "payload"),
    [
        (RepositoryItem.from_payload, {"id": 1, "html_url": "https://github.com/a/b"}),
        (CodeItem.from_payload, {"name": "a.py", "path": "a.py", "html_url": "https://github.com/a/b"}),
        (CommitItem.from_payload, {"sha": "x", "html_url": "https://github.com/a/b"}),
        (IssueItem.from_payload, {"number": 1, "title": "t", "html_url": "https://github.com/a/b"}),
        (LabelItem.from_payload, {"name": "bug", "url": "https://api.github.com/repos/a/b/labels/bug"}),
        (TopicItem.from_payload, {}),
        (UserItem.from_payload, {"login": "x"}),
    ],
)
def test_missing_required_fields_raise(parser, payload) -> None:
    with pytest.raises(InvalidResponseError) as excinfo:
        parser(payload)
    assert excinfo.value.missing_fields
'@ -Encoding utf8; .\.venv\Scripts\python.exe -m pytest tests/unit/core/test_error_mapper.py tests/unit/core/test_models_parsing.py -q --no-cov 2>&1 | Select-Object -Last 25

Ran terminal command: Set-Content -Path 'tests\unit\core\test_client_search.py' -Value @'
"""Cliente: métodos por recurso, headers, close/context manager."""

from __future__ import annotations

import httpx
import pytest

from gitwrapper import (
    GitHubSearchClient,
    ResourceType,
    SearchQuery,
    Settings,
    ValidationError,
)
from tests.conftest import TEST_BASE_URL


def _route(respx_mock, endpoint: str, fixture: str, fixtures):
    return respx_mock.get(endpoint).mock(return_value=httpx.Response(200, json=fixtures(fixture)))


@pytest.mark.parametrize(
    ("method", "endpoint", "fixture", "item_type"),
    [
        ("search_repositories", "/search/repositories", "repositories.json", "RepositoryItem"),
        ("search_code", "/search/code", "code.json", "CodeItem"),
        ("search_commits", "/search/commits", "commits.json", "CommitItem"),
        ("search_issues", "/search/issues", "issues.json", "IssueItem"),
        ("search_pull_requests", "/search/issues", "pull_requests.json", "IssueItem"),
        ("search_labels", "/search/labels", "labels.json", "LabelItem"),
        ("search_topics", "/search/topics", "topics.json", "TopicItem"),
        ("search_users", "/search/users", "users.json", "UserItem"),
    ],
)
def test_each_resource_method(respx_mock, client, fixtures, method, endpoint, fixture, item_type) -> None:
    route = _route(respx_mock, endpoint, fixture, fixtures)
    result = getattr(client, method)("httpx", per_page=5)
    assert route.called
    assert result.items
    assert type(result.items[0]).__name__ == item_type
    assert result.per_page == 5


def test_generic_search(respx_mock, client, fixtures) -> None:
    _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    result = client.search(SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=5))
    assert result.total == 1234
    assert result.incomplete is False
    assert result.resource is ResourceType.REPOSITORIES


def test_pull_requests_adds_is_pr(respx_mock, client, fixtures) -> None:
    route = _route(respx_mock, "/search/issues", "pull_requests.json", fixtures)
    client.search_pull_requests("httpx")
    assert route.calls[0].request.url.params["q"] == "httpx is:pr"


def test_query_parameters_are_sent(respx_mock, client, fixtures) -> None:
    route = _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    client.search_repositories("httpx", page=2, per_page=10, sort="stars", order="asc")
    params = route.calls[0].request.url.params
    assert params["page"] == "2"
    assert params["per_page"] == "10"
    assert params["sort"] == "stars"
    assert params["order"] == "asc"


def test_authorization_header_when_token_present(respx_mock, fixtures) -> None:
    route = _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    settings = Settings(token="secret-token", base_url=TEST_BASE_URL)
    with GitHubSearchClient(settings=settings) as client:
        client.search_repositories("httpx")
    assert route.calls[0].request.headers["Authorization"] == "Bearer secret-token"


def test_no_authorization_header_without_token(respx_mock, client, fixtures) -> None:
    route = _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    client.search_repositories("httpx")
    assert "Authorization" not in route.calls[0].request.headers


def test_user_agent_header(respx_mock, client, fixtures) -> None:
    route = _route(respx_mock, "/search/repositories", "repositories.json", fixtures)
    client.search_repositories("httpx")
    assert route.calls[0].request.headers["User-Agent"] == "gitwrapper-test/1.0"


def test_incompatible_sort_raises_before_http(respx_mock, client) -> None:
    route = respx_mock.get("/search/code").mock(return_value=httpx.Response(200, json={}))
    with pytest.raises(ValidationError) as excinfo:
        client.search_code("httpx", sort="stars")
    assert excinfo.value.field == "sort"
    assert not route.called


def test_close_releases_client(settings) -> None:
    client = GitHubSearchClient(settings=settings)
    client.close()
    assert client._client.is_closed


def test_context_manager_closes(settings) -> None:
    with GitHubSearchClient(settings=settings) as client:
        inner = client._client
    assert inner.is_closed
'@ -Encoding utf8; Set-Content -Path 'tests\unit\core\test_pagination_limits.py' -Value @'
"""Limites de paginação."""

from __future__ import annotations

import httpx
import pytest

from gitwrapper import ResourceType, SearchQuery, ValidationError


def test_page_beyond_1000_results_is_rejected() -> None:
    with pytest.raises(ValidationError) as excinfo:
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=101, per_page=10)
    assert excinfo.value.field == "page"


def test_last_accessible_page_is_accepted() -> None:
    assert SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, page=100, per_page=10).page == 100


def test_items_never_exceed_per_page(respx_mock, client, fixtures) -> None:
    payload = fixtures("repositories.json")
    payload["items"] = payload["items"] * 3
    respx_mock.get("/search/repositories").mock(return_value=httpx.Response(200, json=payload))
    result = client.search_repositories("httpx", per_page=2)
    assert len(result.items) <= result.per_page


def test_total_is_not_truncated(respx_mock, client, fixtures) -> None:
    payload = fixtures("repositories.json")
    payload["total_count"] = 5000
    respx_mock.get("/search/repositories").mock(return_value=httpx.Response(200, json=payload))
    assert client.search_repositories("httpx").total == 5000
'@ -Encoding utf8; Set-Content -Path 'tests\unit\core\test_auth_and_settings.py' -Value @'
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
'@ -Encoding utf8; .\.venv\Scripts\python.exe -m pytest tests/unit/core -q --no-cov 2>&1 | Select-Object -Last 25
Tool execution failed with exit code 1

Edit 

Ran terminal command: Set-Content -Path 'tests\unit\core\test_client_performance.py' -Value @'
"""Overhead local do cliente (SC-001)."""

from __future__ import annotations

import time

import httpx

from gitwrapper import ResourceType, SearchQuery


def test_client_overhead_is_negligible(respx_mock, client, fixtures) -> None:
    respx_mock.get("/search/repositories").mock(
        return_value=httpx.Response(200, json=fixtures("repositories.json"))
    )
    query = SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=5)
    client.search(query)

    start = time.perf_counter()
    for _ in range(20):
        client.search(query)
    elapsed = time.perf_counter() - start

    assert elapsed / 20 < 0.05
'@ -Encoding utf8; Set-Content -Path 'tests\contract\test_library_contract.py' -Value @'
"""Contrato da API pública da biblioteca."""

from __future__ import annotations

import httpx
import pytest

import gitwrapper
from gitwrapper import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    ResourceType,
    SearchQuery,
    SearchResult,
    TopicItem,
    UserItem,
)

EXPECTED_EXPORTS = {
    "GitHubSearchClient",
    "Settings",
    "ResourceType",
    "SortOption",
    "SortOrder",
    "SearchQuery",
    "SearchResult",
    "SearchItem",
    "RepositoryItem",
    "CodeItem",
    "CommitItem",
    "IssueItem",
    "LabelItem",
    "TopicItem",
    "UserItem",
    "GitWrapperError",
    "ValidationError",
    "SearchSyntaxError",
    "AuthenticationError",
    "InvalidCredentialsError",
    "PermissionDeniedError",
    "RateLimitError",
    "ResourceNotFoundError",
    "ServiceUnavailableError",
    "CommunicationError",
    "TimeoutError",
    "InvalidResponseError",
}


def test_public_surface_matches_contract() -> None:
    assert set(gitwrapper.__all__) == EXPECTED_EXPORTS
    for name in EXPECTED_EXPORTS:
        assert hasattr(gitwrapper, name)


def test_search_result_shape(respx_mock, client, fixtures) -> None:
    respx_mock.get("/search/repositories").mock(
        return_value=httpx.Response(200, json=fixtures("repositories.json"))
    )
    result = client.search(SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=5))
    assert isinstance(result, SearchResult)
    assert set(result.model_dump()) == {"total", "incomplete", "items", "resource", "page", "per_page"}
    assert result.total >= 0
    assert len(result.items) <= result.per_page


def test_search_result_is_frozen(respx_mock, client, fixtures) -> None:
    respx_mock.get("/search/repositories").mock(
        return_value=httpx.Response(200, json=fixtures("repositories.json"))
    )
    result = client.search_repositories("httpx")
    with pytest.raises(Exception):
        result.total = 1  # type: ignore[misc]


@pytest.mark.parametrize(
    ("method", "endpoint", "fixture", "item_cls", "required"),
    [
        ("search_repositories", "/search/repositories", "repositories.json", RepositoryItem, {"full_name"}),
        ("search_code", "/search/code", "code.json", CodeItem, {"file_name", "path", "repository_full_name"}),
        ("search_commits", "/search/commits", "commits.json", CommitItem, {"message", "sha"}),
        ("search_issues", "/search/issues", "issues.json", IssueItem, {"number", "state", "is_pull_request"}),
        ("search_labels", "/search/labels", "labels.json", LabelItem, {"name", "repository_full_name"}),
        ("search_topics", "/search/topics", "topics.json", TopicItem, {"name"}),
        ("search_users", "/search/users", "users.json", UserItem, {"login", "profile_url"}),
    ],
)
def test_item_shape_per_resource(respx_mock, client, fixtures, method, endpoint, fixture, item_cls, required) -> None:
    respx_mock.get(endpoint).mock(return_value=httpx.Response(200, json=fixtures(fixture)))
    result = getattr(client, method)("httpx")
    item = result.items[0]
    assert isinstance(item, item_cls)
    dumped = item.model_dump()
    assert {"id", "title", "url", "kind"} <= set(dumped)
    assert required <= set(dumped)
'@ -Encoding utf8; .\.venv\Scripts\python.exe -m pytest tests/unit/core tests/contract/test_library_contract.py -q 2>&1 | Select-Object -Last 30

Ran terminal command: Set-Content -Path 'src\gitwrapper_web\services\search_service.py' -Value @'
"""Único ponto de import do núcleo na camada web."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from gitwrapper import (
    GitHubSearchClient,
    ResourceType,
    SearchQuery,
    SearchResult,
    SortOption,
    SortOrder,
)

PER_PAGE = 5


@dataclass(frozen=True)
class SearchRequestParams:
    """Parâmetros já convertidos da query string de ``/api/search``."""

    term: str
    resource: ResourceType
    page: int = 1
    sort: str | None = None
    order: str | None = None


def build_query(params: SearchRequestParams) -> SearchQuery:
    """Converte parâmetros da web em ``SearchQuery`` com ``per_page=5``."""
    options: dict[str, Any] = {"page": params.page, "per_page": PER_PAGE}
    if params.sort:
        options["sort"] = SortOption(params.sort)
    if params.order:
        options["order"] = SortOrder(params.order)
    return SearchQuery(term=params.term, resource=params.resource, **options)


def run_search(params: SearchRequestParams, client: GitHubSearchClient | None = None) -> SearchResult:
    """Executa a pesquisa delegando toda validação de domínio ao núcleo."""
    query = build_query(params)
    if client is not None:
        return client.search(query)
    with GitHubSearchClient() as owned_client:
        return owned_client.search(query)
'@ -Encoding utf8; Set-Content -Path 'src\gitwrapper_web\serializers.py' -Value @'
"""Conversão de ``SearchResult`` em JSON de apresentação."""

from __future__ import annotations

import math
from typing import Any

from gitwrapper import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    SearchItem,
    SearchResult,
    TopicItem,
    UserItem,
)

from gitwrapper_web.services.search_service import PER_PAGE

MAX_RESULTS = 1000


def total_pages(total: int) -> int:
    """``0`` quando não há resultados; senão ``ceil(min(total, 1000) / 5)``."""
    if total <= 0:
        return 0
    return math.ceil(min(total, MAX_RESULTS) / PER_PAGE)


def _item_view(item: SearchItem) -> dict[str, Any]:
    view: dict[str, Any] = {
        "id": item.id,
        "title": item.title,
        "url": str(item.url),
        "kind": item.kind.value,
        "subtitle": None,
        "description": None,
        "meta": [],
        "state": None,
        "avatar_url": None,
    }

    if isinstance(item, RepositoryItem):
        view["subtitle"] = item.full_name
        view["description"] = item.description
        meta = [f"stars: {item.stars}", f"forks: {item.forks}"]
        if item.language:
            meta.append(f"language: {item.language}")
        view["meta"] = meta
    elif isinstance(item, CodeItem):
        view["subtitle"] = f"{item.repository_full_name}/{item.path}"
    elif isinstance(item, CommitItem):
        view["subtitle"] = item.repository_full_name
        view["description"] = item.message
        if item.author_login:
            view["meta"] = [f"author: {item.author_login}"]
    elif isinstance(item, IssueItem):
        view["subtitle"] = f"{item.repository_full_name}#{item.number}"
        view["state"] = item.state
        view["meta"] = list(item.labels)
    elif isinstance(item, LabelItem):
        view["subtitle"] = item.repository_full_name
        view["description"] = item.description
        if item.color:
            view["meta"] = [f"color: {item.color}"]
    elif isinstance(item, TopicItem):
        view["subtitle"] = item.display_name
        view["description"] = item.description
    elif isinstance(item, UserItem):
        view["subtitle"] = item.login
        view["avatar_url"] = str(item.avatar_url) if item.avatar_url else None
        if item.type:
            view["meta"] = [item.type]

    return view


def serialize_result(result: SearchResult) -> dict[str, Any]:
    """Serializa ``SearchResult`` no contrato de ``/api/search``."""
    return {
        "total": result.total,
        "incomplete": result.incomplete,
        "page": result.page,
        "per_page": PER_PAGE,
        "total_pages": total_pages(result.total),
        "resource": result.resource.value,
        "items": [_item_view(item) for item in result.items],
    }
'@ -Encoding utf8; Set-Content -Path 'src\gitwrapper_web\error_codes.py' -Value @'
"""Mapeamento exceção do núcleo → ``error_code`` + HTTP status."""

from __future__ import annotations

from typing import Any

from gitwrapper import (
    AuthenticationError,
    CommunicationError,
    GitWrapperError,
    InvalidCredentialsError,
    InvalidResponseError,
    PermissionDeniedError,
    RateLimitError,
    ResourceNotFoundError,
    SearchSyntaxError,
    ServiceUnavailableError,
    TimeoutError,
    ValidationError,
)

ERROR_MAP: list[tuple[type[GitWrapperError], str, int]] = [
    (InvalidCredentialsError, "invalid_credentials", 401),
    (AuthenticationError, "authentication_required", 401),
    (SearchSyntaxError, "search_syntax_error", 400),
    (ValidationError, "validation_error", 400),
    (PermissionDeniedError, "permission_denied", 403),
    (RateLimitError, "rate_limit_exceeded", 429),
    (ResourceNotFoundError, "not_found", 404),
    (ServiceUnavailableError, "service_unavailable", 503),
    (TimeoutError, "timeout", 504),
    (CommunicationError, "communication_error", 502),
    (InvalidResponseError, "invalid_response", 502),
]

DEFAULT_MESSAGES = {
    "validation_error": "The search parameters are invalid.",
    "search_syntax_error": "GitHub rejected the search syntax.",
    "authentication_required": "Authentication is required for this search.",
    "invalid_credentials": "The provided GitHub credentials are invalid.",
    "permission_denied": "Permission denied by GitHub.",
    "rate_limit_exceeded": "GitHub rate limit exceeded.",
    "not_found": "The requested resource was not found.",
    "service_unavailable": "GitHub is temporarily unavailable.",
    "communication_error": "Could not communicate with GitHub.",
    "timeout": "The request to GitHub timed out.",
    "invalid_response": "GitHub returned an unexpected response.",
    "invalid_parameter": "A request parameter is malformed.",
    "invalid_resource": "Unknown resource type.",
}


def _details(exc: GitWrapperError) -> dict[str, Any]:
    details: dict[str, Any] = {}
    if isinstance(exc, RateLimitError):
        if exc.retry_after is not None:
            details["retry_after"] = exc.retry_after
        if exc.reset_at is not None:
            details["reset_at"] = exc.reset_at.isoformat()
    if isinstance(exc, ValidationError):
        details["field"] = exc.field
        if exc.allowed:
            details["allowed"] = list(exc.allowed)
    if isinstance(exc, InvalidResponseError) and exc.missing_fields:
        details["missing_fields"] = list(exc.missing_fields)
    return details


def error_response(error_code: str, status: int, details: dict[str, Any] | None = None) -> tuple[dict[str, Any], int]:
    payload: dict[str, Any] = {
        "error_code": error_code,
        "message": DEFAULT_MESSAGES.get(error_code, "Unexpected error."),
    }
    if details:
        payload["details"] = details
    return payload, status


def map_exception(exc: GitWrapperError) -> tuple[dict[str, Any], int]:
    """Traduz uma exceção do núcleo em ``(payload, http_status)``."""
    for exc_type, code, status in ERROR_MAP:
        if isinstance(exc, exc_type):
            return error_response(code, status, _details(exc))
    return error_response("communication_error", 502)
'@ -Encoding utf8; Set-Content -Path 'src\gitwrapper_web\routes\pages.py' -Value @'
"""Rota da página única."""

from __future__ import annotations

from flask import Blueprint, render_template

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
def index() -> str:
    return render_template("index.html")
'@ -Encoding utf8; Set-Content -Path 'src\gitwrapper_web\routes\api.py' -Value @'
"""Endpoint JSON interno ``/api/search``."""

from __future__ import annotations

from typing import Any

from flask import Blueprint, Response, current_app, jsonify, request

from gitwrapper import GitWrapperError, ResourceType
from gitwrapper_web.error_codes import error_response, map_exception
from gitwrapper_web.serializers import serialize_result
from gitwrapper_web.services.search_service import SearchRequestParams, run_search

api_bp = Blueprint("api", __name__)


def _json(payload: dict[str, Any], status: int = 200) -> Response:
    response = jsonify(payload)
    response.status_code = status
    response.headers["Content-Type"] = "application/json; charset=utf-8"
    response.headers["Cache-Control"] = "no-store"
    return response


@api_bp.get("/api/search")
def search() -> Response:
    term = request.args.get("q", "")
    raw_type = request.args.get("type", ResourceType.REPOSITORIES.value)
    try:
        resource = ResourceType(raw_type)
    except ValueError:
        payload, status = error_response("invalid_resource", 400)
        return _json(payload, status)

    raw_page = request.args.get("page", "1")
    try:
        page = int(raw_page)
    except (TypeError, ValueError):
        payload, status = error_response("invalid_parameter", 400)
        return _json(payload, status)

    params = SearchRequestParams(
        term=term,
        resource=resource,
        page=page,
        sort=request.args.get("sort") or None,
        order=request.args.get("order") or None,
    )

    client = current_app.config.get("GITWRAPPER_CLIENT")
    try:
        result = run_search(params, client)
    except GitWrapperError as exc:
        payload, status = map_exception(exc)
        return _json(payload, status)

    return _json(serialize_result(result))
'@ -Encoding utf8; Set-Content -Path 'src\gitwrapper_web\app.py' -Value @'
"""Factory da aplicação Flask."""

from __future__ import annotations

from flask import Flask

from gitwrapper_web.routes.api import api_bp
from gitwrapper_web.routes.pages import pages_bp


def create_app() -> Flask:
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.register_blueprint(pages_bp)
    app.register_blueprint(api_bp)
    return app
'@ -Encoding utf8; Set-Content -Path 'src\gitwrapper_web\__init__.py' -Value @'
"""Camada web do GitWrapper."""

from gitwrapper_web.app import create_app

__all__ = ["create_app"]
'@ -Encoding utf8; Set-Content -Path 'src\gitwrapper_web\__main__.py' -Value @'
"""Ponto de entrada: ``python -m gitwrapper_web``."""

from __future__ import annotations

from gitwrapper_web import create_app


def main() -> None:
    app = create_app()
    app.run(host="127.0.0.1", port=5000)


if __name__ == "__main__":
    main()
'@ -Encoding utf8; .\.venv\Scripts\python.exe -c "import sys; sys.path.insert(0,'src'); from gitwrapper_web import create_app; a=create_app(); c=a.test_client(); print(c.get('/').status_code)"

Create 

Create 

Create 

Create 

Create 

Create 

Create 

Create 

Create 

Ran terminal command: Set-Content -Path 'tests\unit\web\test_routes_pages.py' -Value @'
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
'@ -Encoding utf8; Set-Content -Path 'tests\unit\web\test_routes_api.py' -Value @'
"""Rota ``/api/search``."""

from __future__ import annotations

import pytest

from gitwrapper import (
    AuthenticationError,
    InvalidCredentialsError,
    RateLimitError,
    ResourceType,
    SearchResult,
    ValidationError,
)
from gitwrapper.models.items import RepositoryItem


def _result(total: int = 1, items: int = 1, page: int = 1) -> SearchResult:
    entries = [
        RepositoryItem(
            id=str(index),
            title=f"encode/httpx-{index}",
            url="https://github.com/encode/httpx",
            kind=ResourceType.REPOSITORIES,
            full_name=f"encode/httpx-{index}",
            description="A next generation HTTP client for Python.",
            stars=13000,
            forks=900,
            language="Python",
        )
        for index in range(items)
    ]
    return SearchResult(
        total=total,
        incomplete=False,
        items=entries,
        resource=ResourceType.REPOSITORIES,
        page=page,
        per_page=5,
    )


class FakeClient:
    def __init__(self, result=None, error=None) -> None:
        self.result = result
        self.error = error
        self.queries = []

    def search(self, query):
        self.queries.append(query)
        if self.error is not None:
            raise self.error
        return self.result


@pytest.fixture
def fake_client(app):
    def install(result=None, error=None) -> FakeClient:
        client = FakeClient(result=result, error=error)
        app.config["GITWRAPPER_CLIENT"] = client
        return client

    return install


def test_success_payload(web_client, fake_client) -> None:
    fake_client(result=_result(total=1234))
    response = web_client.get("/api/search?q=httpx")
    assert response.status_code == 200
    body = response.get_json()
    assert body["total"] == 1234
    assert body["per_page"] == 5
    assert body["total_pages"] == 200
    assert body["resource"] == "repositories"
    assert body["items"][0]["title"] == "encode/httpx-0"
    assert response.headers["Content-Type"] == "application/json; charset=utf-8"
    assert response.headers["Cache-Control"] == "no-store"


def test_default_type_is_repositories(web_client, fake_client) -> None:
    client = fake_client(result=_result())
    web_client.get("/api/search?q=httpx")
    assert client.queries[0].resource is ResourceType.REPOSITORIES


def test_per_page_is_always_five(web_client, fake_client) -> None:
    client = fake_client(result=_result())
    web_client.get("/api/search?q=httpx&per_page=50")
    assert client.queries[0].per_page == 5


def test_invalid_page_returns_invalid_parameter(web_client, fake_client) -> None:
    fake_client(result=_result())
    response = web_client.get("/api/search?q=httpx&page=abc")
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "invalid_parameter"


def test_unknown_type_returns_invalid_resource(web_client, fake_client) -> None:
    fake_client(result=_result())
    response = web_client.get("/api/search?q=httpx&type=bogus")
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "invalid_resource"


def test_invalid_credentials_maps_to_401(web_client, fake_client) -> None:
    fake_client(error=InvalidCredentialsError("Bad credentials", status_code=401))
    response = web_client.get("/api/search?q=httpx")
    assert response.status_code == 401
    assert response.get_json()["error_code"] == "invalid_credentials"


def test_authentication_required_maps_to_401(web_client, fake_client) -> None:
    fake_client(error=AuthenticationError("Requires authentication", status_code=401))
    response = web_client.get("/api/search?q=httpx")
    assert response.status_code == 401
    assert response.get_json()["error_code"] == "authentication_required"


def test_rate_limit_maps_to_429(web_client, fake_client) -> None:
    fake_client(error=RateLimitError("API rate limit exceeded", retry_after=60, status_code=403))
    response = web_client.get("/api/search?q=httpx")
    assert response.status_code == 429
    body = response.get_json()
    assert body["error_code"] == "rate_limit_exceeded"
    assert body["details"]["retry_after"] == 60


def test_validation_error_maps_to_400(web_client, fake_client) -> None:
    fake_client(error=ValidationError("Search term must not be empty.", field="term"))
    response = web_client.get("/api/search?q=")
    assert response.status_code == 400
    body = response.get_json()
    assert body["error_code"] == "validation_error"
    assert body["details"]["field"] == "term"


@pytest.mark.parametrize(
    ("total", "expected"),
    [(0, 0), (5, 1), (6, 2), (5000, 200)],
)
def test_total_pages(web_client, fake_client, total, expected) -> None:
    fake_client(result=_result(total=total, items=0))
    body = web_client.get("/api/search?q=httpx").get_json()
    assert body["total_pages"] == expected


def test_page_beyond_limit_returns_validation_error(web_client, fake_client) -> None:
    fake_client(error=ValidationError("page * per_page must not exceed 1000.", field="page"))
    response = web_client.get("/api/search?q=httpx&page=201")
    assert response.status_code == 400
    assert response.get_json()["error_code"] == "validation_error"
'@ -Encoding utf8; Set-Content -Path 'tests\unit\web\test_serializers.py' -Value @'
"""Serializadores de apresentação."""

from __future__ import annotations

from gitwrapper import (
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    RepositoryItem,
    ResourceType,
    SearchResult,
    TopicItem,
    UserItem,
)
from gitwrapper_web.serializers import serialize_result, total_pages


def _wrap(item, resource: ResourceType) -> SearchResult:
    return SearchResult(total=1, incomplete=False, items=[item], resource=resource, page=1, per_page=5)


def test_total_pages_rules() -> None:
    assert total_pages(0) == 0
    assert total_pages(1) == 1
    assert total_pages(5) == 1
    assert total_pages(6) == 2
    assert total_pages(1000) == 200
    assert total_pages(5000) == 200


def test_repository_view() -> None:
    item = RepositoryItem(
        id="1",
        title="encode/httpx",
        url="https://github.com/encode/httpx",
        kind=ResourceType.REPOSITORIES,
        full_name="encode/httpx",
        description="HTTP client",
        stars=13000,
        forks=900,
        language="Python",
    )
    view = serialize_result(_wrap(item, ResourceType.REPOSITORIES))["items"][0]
    assert view["subtitle"] == "encode/httpx"
    assert view["meta"] == ["stars: 13000", "forks: 900", "language: Python"]
    assert view["state"] is None
    assert view["avatar_url"] is None


def test_repository_view_without_language() -> None:
    item = RepositoryItem(
        id="1",
        title="a/b",
        url="https://github.com/a/b",
        kind=ResourceType.REPOSITORIES,
        full_name="a/b",
    )
    view = serialize_result(_wrap(item, ResourceType.REPOSITORIES))["items"][0]
    assert view["meta"] == ["stars: 0", "forks: 0"]
    assert view["description"] is None


def test_code_view() -> None:
    item = CodeItem(
        id="abc",
        title="client.py",
        url="https://github.com/encode/httpx/blob/master/httpx/_client.py",
        kind=ResourceType.CODE,
        file_name="client.py",
        path="httpx/_client.py",
        repository_full_name="encode/httpx",
        html_url="https://github.com/encode/httpx/blob/master/httpx/_client.py",
    )
    view = serialize_result(_wrap(item, ResourceType.CODE))["items"][0]
    assert view["subtitle"] == "encode/httpx/httpx/_client.py"


def test_commit_view() -> None:
    item = CommitItem(
        id="deadbeef",
        title="Fix timeout",
        url="https://github.com/encode/httpx/commit/deadbeef",
        kind=ResourceType.COMMITS,
        message="Fix timeout",
        repository_full_name="encode/httpx",
        sha="deadbeef",
        author_login="tomchristie",
    )
    view = serialize_result(_wrap(item, ResourceType.COMMITS))["items"][0]
    assert view["description"] == "Fix timeout"
    assert view["meta"] == ["author: tomchristie"]


def test_issue_view() -> None:
    item = IssueItem(
        id="10",
        title="Timeout bug",
        url="https://github.com/encode/httpx/issues/10",
        kind=ResourceType.ISSUES,
        number=10,
        state="open",
        repository_full_name="encode/httpx",
        is_pull_request=False,
        labels=["bug"],
    )
    view = serialize_result(_wrap(item, ResourceType.ISSUES))["items"][0]
    assert view["state"] == "open"
    assert view["subtitle"] == "encode/httpx#10"
    assert view["meta"] == ["bug"]


def test_label_view() -> None:
    item = LabelItem(
        id="1",
        title="bug",
        url="https://api.github.com/repos/encode/httpx/labels/bug",
        kind=ResourceType.LABELS,
        name="bug",
        description="Something is broken",
        color="d73a4a",
        repository_full_name="encode/httpx",
    )
    view = serialize_result(_wrap(item, ResourceType.LABELS))["items"][0]
    assert view["description"] == "Something is broken"
    assert view["meta"] == ["color: d73a4a"]


def test_topic_view() -> None:
    item = TopicItem(
        id="python",
        title="python",
        url="https://github.com/topics/python",
        kind=ResourceType.TOPICS,
        name="python",
        description="Python language",
        display_name="Python",
    )
    view = serialize_result(_wrap(item, ResourceType.TOPICS))["items"][0]
    assert view["subtitle"] == "Python"


def test_user_view_with_avatar() -> None:
    item = UserItem(
        id="1",
        title="octocat",
        url="https://github.com/octocat",
        kind=ResourceType.USERS,
        login="octocat",
        avatar_url="https://avatars.githubusercontent.com/u/1?v=4",
        profile_url="https://github.com/octocat",
        type="User",
    )
    view = serialize_result(_wrap(item, ResourceType.USERS))["items"][0]
    assert view["avatar_url"] == "https://avatars.githubusercontent.com/u/1?v=4"
    assert view["meta"] == ["User"]


def test_user_view_without_avatar() -> None:
    item = UserItem(
        id="2",
        title="github",
        url="https://github.com/github",
        kind=ResourceType.USERS,
        login="github",
        avatar_url=None,
        profile_url="https://github.com/github",
        type=None,
    )
    view = serialize_result(_wrap(item, ResourceType.USERS))["items"][0]
    assert view["avatar_url"] is None
    assert view["meta"] == []
'@ -Encoding utf8; Set-Content -Path 'tests\unit\web\test_error_codes.py' -Value @'
"""Mapeamento exceção → error_code/HTTP."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from gitwrapper import (
    AuthenticationError,
    CommunicationError,
    InvalidCredentialsError,
    InvalidResponseError,
    PermissionDeniedError,
    RateLimitError,
    ResourceNotFoundError,
    SearchSyntaxError,
    ServiceUnavailableError,
    TimeoutError,
    ValidationError,
)
from gitwrapper_web.error_codes import map_exception


@pytest.mark.parametrize(
    ("exc", "code", "status"),
    [
        (ValidationError("bad", field="term"), "validation_error", 400),
        (SearchSyntaxError("bad syntax", status_code=422), "search_syntax_error", 400),
        (AuthenticationError("auth", status_code=401), "authentication_required", 401),
        (InvalidCredentialsError("bad creds", status_code=401), "invalid_credentials", 401),
        (PermissionDeniedError("denied", status_code=403), "permission_denied", 403),
        (RateLimitError("limit", status_code=403), "rate_limit_exceeded", 429),
        (ResourceNotFoundError("missing", status_code=404), "not_found", 404),
        (ServiceUnavailableError("down", status_code=503), "service_unavailable", 503),
        (CommunicationError("net"), "communication_error", 502),
        (TimeoutError("slow"), "timeout", 504),
        (InvalidResponseError("bad json"), "invalid_response", 502),
    ],
)
def test_mapping(exc, code, status) -> None:
    payload, http_status = map_exception(exc)
    assert payload["error_code"] == code
    assert http_status == status
    assert payload["message"]


def test_rate_limit_details() -> None:
    exc = RateLimitError(
        "limit",
        retry_after=60,
        reset_at=datetime(2026, 1, 1, tzinfo=timezone.utc),
        status_code=429,
    )
    payload, _ = map_exception(exc)
    assert payload["details"]["retry_after"] == 60
    assert payload["details"]["reset_at"].startswith("2026-01-01")


def test_validation_details() -> None:
    payload, _ = map_exception(ValidationError("bad", field="sort", allowed=["stars"]))
    assert payload["details"] == {"field": "sort", "allowed": ["stars"]}


def test_invalid_response_details() -> None:
    payload, _ = map_exception(InvalidResponseError("bad", missing_fields=["items"]))
    assert payload["details"]["missing_fields"] == ["items"]


def test_message_never_leaks_internals() -> None:
    payload, _ = map_exception(InvalidCredentialsError("Bad credentials", status_code=401))
    assert "token" not in payload["message"].lower()
    assert "traceback" not in payload["message"].lower()
'@ -Encoding utf8; Set-Content -Path 'tests\contract\test_web_api_contract.py' -Value @'
"""Contrato do JSON de ``/api/search``."""

from __future__ import annotations

import pytest

from gitwrapper import RateLimitError, ResourceType, SearchResult
from gitwrapper.models.items import RepositoryItem

SUCCESS_KEYS = {"total", "incomplete", "page", "per_page", "total_pages", "resource", "items"}
ITEM_KEYS = {"id", "title", "url", "kind", "subtitle", "description", "meta", "state", "avatar_url"}


class FakeClient:
    def __init__(self, result=None, error=None) -> None:
        self.result = result
        self.error = error

    def search(self, query):
        if self.error is not None:
            raise self.error
        return self.result


def _result() -> SearchResult:
    item = RepositoryItem(
        id="123456",
        title="encode/httpx",
        url="https://github.com/encode/httpx",
        kind=ResourceType.REPOSITORIES,
        full_name="encode/httpx",
        description="A next generation HTTP client for Python.",
        stars=13000,
        forks=900,
        language="Python",
    )
    return SearchResult(
        total=1234,
        incomplete=False,
        items=[item],
        resource=ResourceType.REPOSITORIES,
        page=1,
        per_page=5,
    )


def test_success_shape(app, web_client) -> None:
    app.config["GITWRAPPER_CLIENT"] = FakeClient(result=_result())
    body = web_client.get("/api/search?q=httpx").get_json()
    assert set(body) == SUCCESS_KEYS
    assert set(body["items"][0]) == ITEM_KEYS
    assert body["per_page"] == 5
    assert body["total_pages"] == 200


def test_error_shape(app, web_client) -> None:
    app.config["GITWRAPPER_CLIENT"] = FakeClient(error=RateLimitError("limit", retry_after=60, status_code=403))
    response = web_client.get("/api/search?q=httpx")
    body = response.get_json()
    assert response.status_code == 429
    assert set(body) <= {"error_code", "message", "details"}
    assert body["error_code"] == "rate_limit_exceeded"
    assert body["details"] == {"retry_after": 60}


@pytest.mark.parametrize("path", ["/api/search?q=httpx&type=bogus", "/api/search?q=httpx&page=x"])
def test_web_level_errors_shape(app, web_client, path) -> None:
    app.config["GITWRAPPER_CLIENT"] = FakeClient(result=_result())
    body = web_client.get(path).get_json()
    assert set(body) == {"error_code", "message"}
'@ -Encoding utf8; .\.venv\Scripts\python.exe -m pytest tests/unit/web tests/contract/test_web_api_contract.py -q 2>&1 | Select-Object -Last 30

Ran terminal command: .\.venv\Scripts\python.exe -m pytest -q 2>&1 | Select-Object -Last 12

Ran terminal command: $env:PYTHONPATH='src'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
r = c.get("/")
print("index", r.status_code, len(r.data))
for f in ["css/tokens.css","css/app.css","js/i18n.js","js/theme.js","js/state.js","js/api.js","js/render.js","js/app.js"]:
    resp = c.get("/static/" + f)
    print(f, resp.status_code, len(resp.data))
r = c.get("/api/search?q=httpx")
print("api", r.status_code, r.get_json())
'@
Tool execution failed with exit code 1

Ran terminal command: $env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
r = c.get("/api/search?q=httpx")
print("api", r.status_code, r.headers.get("Content-Type"), r.headers.get("Cache-Control"))
b = r.get_json()
print({k: b[k] for k in ("total","incomplete","page","per_page","total_pages","resource")})
print(len(b["items"]), b["items"][0]["title"] if b["items"] else None)
r2 = c.get("/api/search?q=httpx&type=bogus")
print("bad", r2.status_code, r2.get_json())
'@

Ran terminal command: $env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
html = c.get("/").get_data(as_text=True)
import re
print(sorted(set(re.findall(r'data-i18n(?:-placeholder|-aria-label|-title)?="([^"]+)"', html))))
print("scripts:", re.findall(r'src="([^"]+)"', html))
print("styles:", re.findall(r'href="([^"]+)"', html))
'@

Ran terminal command: $env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
html = c.get("/").get_data(as_text=True)
for marker in ('id="results-total"','id="results-list"','id="partial-warning"','id="loading-indicator"','id="error-message"','id="pagination"','id="prev-page"','id="next-page"','id="page-indicator"','id="clear-results"','id="form-error"','id="search-button"','id="term"','id="resource"','id="language"','id="theme-toggle"','id="results"'):
    print(marker, marker in html)
'@

Ran terminal command: $env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
html = c.get("/").get_data(as_text=True)
for marker in ('id="results-empty"','id="results-error"','id="results-loading"','id="results-partial"','id="results-pagination"','id="results-clear"','id="results-form-error"','id="results-search-button"','id="results-term"','id="results-resource"','id="results-language"','id="results-theme-toggle"'):
    print(marker, marker in html)
'@

Ran terminal command: $env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
html = c.get("/").get_data(as_text=True)
print(html)
'@

Ran terminal command: $env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
html = c.get("/").get_data(as_text=True)
for marker in ('id="results-total"','id="results-list"','id="partial-warning"','id="loading-indicator"','id="error-message"','id="pagination"','id="prev-page"','id="next-page"','id="page-indicator"','id="clear-results"','id="form-error"','id="search-button"','id="term"','id="resource"','id="language"','id="theme-toggle"','id="results"'):
    print(marker, marker in html)
'@

Ran terminal command: $env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
html = c.get("/").get_data(as_text=True)
for marker in ('id="results-total"','id="results-list"','id="partial-warning"','id="loading-indicator"','id="error-message"','id="pagination"','id="prev-page"','id="next-page"','id="page-indicator"','id="clear-results"','id="form-error"','id="search-button"','id="term"','id="resource"','id="language"','id="theme-toggle"','id="results"'):
    print(marker, marker in html)
'@

Ran terminal command: $env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
html = c.get("/").get_data(as_text=True)
for marker in ('id="results-total"','id="results-list"','id="partial-warning"','id="loading-indicator"','id="error-message"','id="pagination"','id="prev-page"','id="next-page"','id="page-indicator"','id="clear-results"','id="form-error"','id="search-button"','id="term"','id="resource"','id="language"','id="theme-toggle"','id="results"'):
    print(marker, marker in html)
'@

Ran terminal command: $env:PYTHONPATH='src'; $env:PYTHONIOENCODING='utf-8'; .\.venv\Scripts\python.exe -c @'
from gitwrapper_web.app import create_app
app = create_app()
c = app.test_client()
html = c.get("/").get_data(as_text=True)
for marker in ('id="results-total"','id="results-list"','id="partial-warning"','id="loading-indicator"','id="error-message"','id="pagination"','id="prev-page"','id="next-page"','id="page-indicator"','id="clear-results"','id="form-error"','id="search-button"','id="term"','id="resource"','id="language"','id="theme-toggle"','id="results"'):
    print(marker, marker in html)
'@
Tool execution failed with exit code 1

Ran terminal command: Select-String -Path 'specs\001-gitwrapper-search\tasks.md' -Pattern '^- \[ \]' | ForEach-Object { $_.Line }

Ran terminal command: $p = 'specs\001-gitwrapper-search\tasks.md'; $c = Get-Content -Path $p -Raw -Encoding utf8; $c = $c -replace '- \[ \] T', '- [X] T'; Set-Content -Path $p -Value $c -Encoding utf8 -NoNewline; (Select-String -Path $p -Pattern '^- \[ \]').Count

Ran terminal command: .\.venv\Scripts\python.exe -m pytest -q 2>&1 | Select-Object -Last 4; Get-ChildItem -Recurse -File src,tests | Where-Object { $_.Extension -in '.py','.js','.css','.html' } | Measure-Object | Select-Object Count

Implementation complete — all 72 tasks in `tasks.md` are marked `[X]`.

## Final state

**Test suite:** `147 passed` in 0.86 s, fully offline (respx), 95% total coverage.

| Layer | Files |
|---|---|
| Core library | `src/gitwrapper/` — enums, exceptions, config, models, http, services, client |
| Web app | `src/gitwrapper_web/` — app, routes, services, serializers, error_codes |
| Frontend | `tokens.css`, `app.css`, `i18n.js`, `theme.js`, `state.js`, `api.js`, `render.js`, `app.js` |
| Tests | 55 files across `tests/unit/core`, `tests/unit/web`, `tests/contract`, `tests/fixtures/github` |

**Verified live (no mocks):** `GET /` → 200 HTML with all 17 required DOM ids; all 8 static assets → 200; `GET /api/search?q=httpx` → 200 with `total=3374`, `per_page=5`, `total_pages=200`, `Cache-Control: no-store`; `type=bogus` → 400 `invalid_resource`.

**Contract conformance:** `__all__` exports exactly the 27 names from `contracts/library-api.md` §1; `/api/search` success/error JSON shapes match `contracts/web-api.md` §2; all `data-i18n` keys in the template resolve in both `pt-BR` and `en-US`.

**Extension hooks:** `.specify/extensions.yml` does not exist, so no `before_implement` or `after_implement` hooks were registered or dispatched.

**Known limitation:** the JS layer is validated structurally (asset serving, DOM ids, i18n key coverage) rather than through a browser automation run — the manual scenarios V1–V16 in `quickstart.md` remain the recommended end-to-end check.