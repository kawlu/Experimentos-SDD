# Data Model — GitWrapper (Fase 1)

**Feature**: `001-gitwrapper-search` | **Date**: 2026-11-22

Todas as entidades do núcleo são modelos `pydantic` v2 (`BaseModel`, `ConfigDict(extra="ignore")` para tolerar campos novos da API). Campos opcionais usam `None` como padrão (EC-13).

---

## 1. Enums

### `ResourceType` (`str, Enum`)

| Valor | Endpoint | Rótulo i18n (chave) |
|-------|----------|---------------------|
| `repositories` | `/search/repositories` | `resource.repositories` |
| `code` | `/search/code` | `resource.code` |
| `commits` | `/search/commits` | `resource.commits` |
| `issues` | `/search/issues` | `resource.issues` |
| `pull_requests` | `/search/issues` + `is:pr` | `resource.pull_requests` |
| `labels` | `/search/labels` | `resource.labels` |
| `topics` | `/search/topics` | `resource.topics` |
| `users` | `/search/users` | `resource.users` |

> A especificação lista oito tipos de recurso: repositórios, código, commits, issues, pull requests, labels, tópicos e usuários. O enum tem 8 valores e a UI apresenta 8 opções (issues e pull requests são opções distintas, compartilhando o endpoint `/search/issues`).

### `SortOrder` (`str, Enum`)

`asc`, `desc`. Padrão: `desc` (comportamento da API).

### `SortOption` (`str, Enum`)

Valores da tabela R1 de research.md. A validação por recurso é feita em `resource_specs.py` (EC-03).

---

## 2. `SearchQuery`

Entrada de toda operação de pesquisa.

| Campo | Tipo | Obrigatório | Padrão | Validação | Requisito |
|-------|------|-------------|--------|-----------|-----------|
| `term` | `str` | sim | — | `strip()` não vazio; tamanho ≤ 256 | FR-002, EC-01 |
| `resource` | `ResourceType` | sim | — | valor do enum | FR-001 |
| `page` | `int` | não | `1` | `1 ≤ page`; `page * per_page ≤ 1000` | FR-004, EC-02, EC-06 |
| `per_page` | `int` | não | `30` | `1 ≤ per_page ≤ 100` | FR-004, EC-02 |
| `sort` | `SortOption \| None` | não | `None` | deve pertencer ao conjunto do recurso | FR-003, EC-03 |
| `order` | `SortOrder` | não | `desc` | enum | FR-003 |

**Regras derivadas**:
- `term` é normalizado com `strip()` antes da validação; o valor normalizado é o enviado em `q`.
- Para `pull_requests`, o serviço acrescenta `is:pr` ao `q` (não altera `SearchQuery.term`).
- `sort` incompatível → `ValidationError` com `field="sort"` e `allowed` listando as opções válidas.

---

## 3. `SearchResult[T]`

Saída padronizada de qualquer pesquisa (FR-005).

| Campo | Tipo | Descrição | Requisito |
|-------|------|-----------|-----------|
| `total` | `int` | `total_count` da API, sem truncamento | FR-005, SC-002 |
| `incomplete` | `bool` | `incomplete_results` da API | FR-005, FR-007, EC-07 |
| `items` | `list[T]` | itens tipados do recurso | FR-005, FR-006 |
| `resource` | `ResourceType` | eco do recurso pesquisado | rastreabilidade |
| `page` | `int` | eco da página solicitada | FR-035 |
| `per_page` | `int` | eco do tamanho de página | FR-035a |

**Invariantes**:
- `len(items) ≤ per_page`.
- `incomplete=True` e `total=0` são estados distintos (FR-007).
- `items` nunca é `None`; ausência de resultados → `[]` (EC-05).

---

## 4. `SearchItem` (base) e itens por recurso

Base comum (FR-006):

| Campo | Tipo | Obrigatório | Observação |
|-------|------|-------------|------------|
| `id` | `str` | sim | convertido para `str` (IDs numéricos ou `node_id`) |
| `title` | `str` | sim | nome/título exibível |
| `url` | `HttpUrl` | sim | link direto para o GitHub |
| `kind` | `ResourceType` | sim | discriminador |

### 4.1 `RepositoryItem`

| Campo | Tipo | Obrigatório | Origem |
|-------|------|-------------|--------|
| `full_name` | `str` | sim | `full_name` |
| `description` | `str \| None` | não | `description` |
| `stars` | `int` | não (0) | `stargazers_count` |
| `forks` | `int` | não (0) | `forks_count` |
| `language` | `str \| None` | não | `language` |
| `updated_at` | `datetime \| None` | não | `updated_at` |

### 4.2 `CodeItem`

| Campo | Tipo | Obrigatório | Origem |
|-------|------|-------------|--------|
| `file_name` | `str` | sim | `name` |
| `path` | `str` | sim | `path` |
| `repository_full_name` | `str` | sim | `repository.full_name` |
| `html_url` | `HttpUrl` | sim | `html_url` |

### 4.3 `CommitItem`

| Campo | Tipo | Obrigatório | Origem |
|-------|------|-------------|--------|
| `message` | `str` | sim | primeira linha de `commit.message` |
| `repository_full_name` | `str` | sim | `repository.full_name` |
| `sha` | `str` | sim | `sha` |
| `author_login` | `str \| None` | não | `author.login` |

### 4.4 `IssueItem` (issues e pull requests)

| Campo | Tipo | Obrigatório | Origem |
|-------|------|-------------|--------|
| `number` | `int` | sim | `number` |
| `state` | `str` | sim | `state` (`open`/`closed`) |
| `repository_full_name` | `str` | sim | derivado de `repository_url` |
| `is_pull_request` | `bool` | sim | `pull_request` presente |
| `labels` | `list[str]` | não (`[]`) | `labels[].name` |

### 4.5 `LabelItem`

| Campo | Tipo | Obrigatório | Origem |
|-------|------|-------------|--------|
| `name` | `str` | sim | `name` |
| `description` | `str \| None` | não | `description` |
| `color` | `str \| None` | não | `color` |
| `repository_full_name` | `str` | sim | derivado de `repository_url` |

### 4.6 `TopicItem`

| Campo | Tipo | Obrigatório | Origem |
|-------|------|-------------|--------|
| `name` | `str` | sim | `name` |
| `description` | `str \| None` | não | `description` |
| `display_name` | `str \| None` | não | `display_name` |

### 4.7 `UserItem`

| Campo | Tipo | Obrigatório | Origem |
|-------|------|-------------|--------|
| `login` | `str` | sim | `login` |
| `avatar_url` | `HttpUrl \| None` | não | `avatar_url` |
| `profile_url` | `HttpUrl` | sim | `html_url` |
| `type` | `str \| None` | não | `type` (`User`/`Organization`) |

**Regra EC-13**: campos opcionais ausentes ou nulos não impedem a construção do item; apenas os campos obrigatórios ausentes geram `InvalidResponseError` (EC-12).

---

## 5. Hierarquia de exceções

```text
GitWrapperError(Exception)
├── ValidationError            # entrada inválida (term, page, per_page, sort)
├── SearchSyntaxError          # sintaxe de busca rejeitada pelo GitHub
├── AuthenticationError        # 401 / operação exige credenciais
├── InvalidCredentialsError    # 401 com credenciais fornecidas inválidas (EC-09)
├── PermissionDeniedError      # 403 sem rate limit esgotado
├── RateLimitError             # 403/429 com rate limit; retry_after/reset_at
├── ResourceNotFoundError      # 404
├── ServiceUnavailableError    # 5xx
├── CommunicationError         # falha de transporte/conexão
├── TimeoutError               # httpx.TimeoutException
└── InvalidResponseError       # JSON inválido ou contrato violado
```

Campos comuns: `message: str` (segura, sem token/URL interna), `status_code: int | None`, `details: dict[str, Any]` (sanitizado).

Campos específicos:
- `ValidationError`: `field: str`, `allowed: list[str] | None`
- `RateLimitError`: `retry_after: int | None`, `reset_at: datetime | None` (sempre com fuso UTC)
- `InvalidResponseError`: `missing_fields: list[str]`

**Regra**: nenhuma exceção de `httpx` é propagada; `raise ... from None` para não expor a cadeia interna em mensagens. `TimeoutError` e `CommunicationError` são classes irmãs e nunca herdam uma da outra: `httpx.TimeoutException` mapeia exclusivamente para `TimeoutError` e qualquer outro `httpx.TransportError` mapeia para `CommunicationError`.

---

## 6. `Settings`

| Campo | Env var | Tipo | Padrão |
|-------|---------|------|--------|
| `token` | `GITHUB_TOKEN` | `str \| None` | `None` |
| `timeout` | `GITWRAPPER_TIMEOUT` | `float` | `10.0` |
| `base_url` | `GITWRAPPER_BASE_URL` | `str` | `https://api.github.com` |
| `user_agent` | `GITWRAPPER_USER_AGENT` | `str` | `gitwrapper/1.0` |

`token` nunca é serializado, logado ou incluído em `repr` (`Field(repr=False)`).

---

## 7. Modelos da camada web

### 7.1 `SearchRequestParams` (query string de `/api/search`)

| Parâmetro | Tipo | Obrigatório | Validação na web |
|-----------|------|-------------|------------------|
| `q` | `str` | sim | apenas presença; conteúdo validado pelo núcleo |
| `type` | `str` | não | padrão `repositories`; valor desconhecido → `400 invalid_resource` |
| `page` | `int` | não | padrão `1`; conversão falha → `400 invalid_parameter` |
| `sort` | `str` | não | repassado ao núcleo |
| `order` | `str` | não | repassado ao núcleo |

> A web **não** reimplementa regras de negócio: apenas converte tipos e delega. Erros de domínio vêm do núcleo.

### 7.2 `SearchResponse` (JSON de `/api/search`)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `total` | `int` | total de ocorrências |
| `incomplete` | `bool` | resultados parciais |
| `page` | `int` | página atual |
| `per_page` | `int` | sempre `5` |
| `total_pages` | `int` | `0` quando `total == 0`; caso contrário `ceil(min(total, 1000) / 5)` |
| `resource` | `str` | recurso pesquisado |
| `items` | `list[ItemView]` | itens já normalizados para exibição |

`ItemView` (campos comuns + específicos):

| Campo | Tipo | Observação |
|-------|------|------------|
| `id` | `str` | |
| `title` | `str` | |
| `url` | `str` | |
| `kind` | `str` | recurso |
| `subtitle` | `str \| None` | repositório, caminho, login etc. |
| `description` | `str \| None` | descrição/mensagem |
| `meta` | `list[str]` | pares rótulo-valor já formatados (ex.: `stars: 42`) |
| `state` | `str \| None` | issues/PRs |
| `avatar_url` | `str \| None` | usuários |

### 7.3 `ErrorResponse`

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `error_code` | `str` | código estável (ver tabela abaixo) |
| `message` | `str` | mensagem segura em inglês (fallback); a UI traduz por `error_code` |
| `details` | `object` | opcional (`retry_after`, `field`, `allowed`) |

| Exceção | `error_code` | HTTP |
|---------|--------------|------|
| `ValidationError` | `validation_error` | 400 |
| `SearchSyntaxError` | `search_syntax_error` | 400 |
| `AuthenticationError` | `authentication_required` | 401 |
| `InvalidCredentialsError` | `invalid_credentials` | 401 |
| `PermissionDeniedError` | `permission_denied` | 403 |
| `RateLimitError` | `rate_limit_exceeded` | 429 |
| `ResourceNotFoundError` | `not_found` | 404 |
| `ServiceUnavailableError` | `service_unavailable` | 503 |
| `CommunicationError` | `communication_error` | 502 |
| `TimeoutError` | `timeout` | 504 |
| `InvalidResponseError` | `invalid_response` | 502 |
| (parâmetro malformado na web) | `invalid_parameter` | 400 |
| (recurso desconhecido) | `invalid_resource` | 400 |

---

## 8. Estado da interface (cliente)

| Campo | Tipo | Descrição |
|-------|------|-----------|
| `term` | `string` | termo digitado |
| `resource` | `string` | recurso selecionado (padrão `repositories`) |
| `page` | `number` | página atual (1-based) |
| `totalPages` | `number` | `0` quando `total === 0`; caso contrário `ceil(min(total,1000)/5)` |
| `total` | `number \| null` | total de ocorrências |
| `incomplete` | `boolean` | aviso de resultados parciais |
| `items` | `ItemView[]` | itens da página |
| `status` | `"idle" \| "loading" \| "success" \| "empty" \| "error"` | estado visual |
| `errorCode` | `string \| null` | código do erro |
| `requestId` | `number` | controle de respostas tardias |
| `language` | `"pt-BR" \| "en-US"` | preferência de idioma |
| `theme` | `"dark" \| "light"` | preferência de tema |

**Transições**:

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> loading: submit válido
    loading --> success: 200 com itens
    loading --> empty: 200 sem itens
    loading --> error: erro
    success --> loading: nova pesquisa / página
    empty --> loading: nova pesquisa
    error --> loading: nova pesquisa
    success --> idle: limpar
    empty --> idle: limpar
    error --> idle: limpar
    loading --> idle: limpar (descarta resposta)
```

**Regras**:
- `loading` mantém `items` anteriores visíveis e desabilita o botão de pesquisa (FR-040).
- `limpar` incrementa `requestId` e oculta o contêiner (FR-030, FR-043).
- Trocar idioma/tema não altera `status`, `items`, `page` (FR-017, FR-049).
