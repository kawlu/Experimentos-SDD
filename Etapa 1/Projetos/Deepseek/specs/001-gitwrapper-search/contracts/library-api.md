# Contract — API pública da biblioteca `gitwrapper`

**Feature**: `001-gitwrapper-search` | **Version**: 1.0.0

Contrato estável consumido por scripts Python e pela camada web. Nenhum símbolo aqui depende de Flask ou de qualquer módulo de `gitwrapper_web` (Princípio I).

---

## 1. Superfície pública (`gitwrapper/__init__.py`)

```python
from gitwrapper import (
    GitHubSearchClient,
    Settings,
    ResourceType,
    SortOption,
    SortOrder,
    SearchQuery,
    SearchResult,
    SearchItem,
    RepositoryItem,
    CodeItem,
    CommitItem,
    IssueItem,
    LabelItem,
    TopicItem,
    UserItem,
    GitWrapperError,
    ValidationError,
    SearchSyntaxError,
    AuthenticationError,
    InvalidCredentialsError,
    PermissionDeniedError,
    RateLimitError,
    ResourceNotFoundError,
    ServiceUnavailableError,
    CommunicationError,
    TimeoutError,
    InvalidResponseError,
)
```

`__all__` declara exatamente esses nomes. Qualquer outro módulo interno (`http`, `services`) é considerado privado.

---

## 2. `GitHubSearchClient`

```python
class GitHubSearchClient:
    def __init__(
        self,
        *,
        token: str | None = None,
        timeout: float | None = None,
        base_url: str | None = None,
        user_agent: str | None = None,
        settings: Settings | None = None,
    ) -> None: ...

    def search(self, query: SearchQuery) -> SearchResult[SearchItem]: ...

    def search_repositories(self, term: str, **options: Any) -> SearchResult[RepositoryItem]: ...
    def search_code(self, term: str, **options: Any) -> SearchResult[CodeItem]: ...
    def search_commits(self, term: str, **options: Any) -> SearchResult[CommitItem]: ...
    def search_issues(self, term: str, **options: Any) -> SearchResult[IssueItem]: ...
    def search_pull_requests(self, term: str, **options: Any) -> SearchResult[IssueItem]: ...
    def search_labels(self, term: str, **options: Any) -> SearchResult[LabelItem]: ...
    def search_topics(self, term: str, **options: Any) -> SearchResult[TopicItem]: ...
    def search_users(self, term: str, **options: Any) -> SearchResult[UserItem]: ...

    def close(self) -> None: ...
    def __enter__(self) -> "GitHubSearchClient": ...
    def __exit__(self, *exc: object) -> None: ...
```

**`**options`** aceita: `page: int = 1`, `per_page: int = 30`, `sort: SortOption | str | None = None`, `order: SortOrder | str = "desc"`.

**Garantias**:
- Nenhum método inicia servidor web ou importa `flask` (FR-012, SC-010).
- `token` explícito tem precedência sobre `GITHUB_TOKEN`; ausência de token não impede consultas públicas (FR-009).
- `timeout` padrão `10.0` s (FR-011b).
- O cliente é reutilizável e mantém um `httpx.Client` interno; `close()` libera recursos.

---

## 3. Contrato de `SearchResult`

Todo método retorna `SearchResult[T]` com:

| Atributo | Tipo | Garantia |
|----------|------|----------|
| `total` | `int` | `>= 0`; valor de `total_count` sem truncamento |
| `incomplete` | `bool` | `True` quando `incomplete_results` é `true` |
| `items` | `list[T]` | `len(items) <= per_page`; `[]` quando não há resultados |
| `resource` | `ResourceType` | recurso pesquisado |
| `page` | `int` | página solicitada |
| `per_page` | `int` | tamanho de página solicitado |

`SearchResult` é imutável (`model_config = ConfigDict(frozen=True)`).

---

## 4. Contrato de erros

| Situação | Exceção | Campos relevantes |
|----------|---------|-------------------|
| `term` vazio/só espaços | `ValidationError` | `field="term"` |
| `term` com mais de 256 caracteres | `ValidationError` | `field="term"` |
| `page < 1` | `ValidationError` | `field="page"` |
| `per_page` fora de 1–100 | `ValidationError` | `field="per_page"` |
| `page * per_page > 1000` | `ValidationError` | `field="page"` |
| `sort` incompatível com recurso | `ValidationError` | `field="sort"`, `allowed` |
| Sintaxe rejeitada (HTTP 422 com indicação de sintaxe) | `SearchSyntaxError` | `status_code=422` |
| HTTP 422 sem indicação de sintaxe | `ValidationError` | `status_code=422` |
| HTTP 401 sem credenciais fornecidas | `AuthenticationError` | `status_code=401` |
| HTTP 401 com credenciais fornecidas | `InvalidCredentialsError` | `status_code=401` |
| HTTP 403 + rate limit esgotado | `RateLimitError` | `retry_after`, `reset_at` |
| HTTP 429 | `RateLimitError` | `retry_after`, `reset_at` |
| HTTP 403 sem rate limit | `PermissionDeniedError` | `status_code=403` |
| HTTP 404 | `ResourceNotFoundError` | `status_code=404` |
| HTTP 5xx | `ServiceUnavailableError` | `status_code` |
| `httpx.TimeoutException` | `TimeoutError` | — |
| Falha de conexão/transporte (`httpx.TransportError` que não seja timeout) | `CommunicationError` | — |
| JSON inválido / campo obrigatório ausente | `InvalidResponseError` | `missing_fields` |

Todas herdam de `GitWrapperError`. Nenhuma exceção de `httpx` escapa do cliente. `TimeoutError` e `CommunicationError` são classes distintas e nunca uma herda da outra (FR-008, EC-11).

---

## 5. Exemplo de uso (script, sem web)

```python
from gitwrapper import GitHubSearchClient, ResourceType, SearchQuery

with GitHubSearchClient() as client:
    result = client.search(
        SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=5)
    )
    print(result.total, result.incomplete)
    for item in result.items:
        print(item.title, item.url)
```

---

## 6. Compatibilidade e versionamento

- SemVer para a API pública; mudanças incompatíveis exigem MAJOR.
- Campos novos em `SearchResult`/itens são aditivos (MINOR).
- `extra="ignore"` nos modelos garante tolerância a campos novos da API do GitHub.
