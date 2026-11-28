# Data Model

## SearchCategory

Enum público com os valores: `repositories`, `code`, `commits`, `issues_pull_requests`, `labels`, `topics`, `users`.

Ordenação compatível é determinada por categoria. A interface não envia ordenação e usa o padrão externo.

## SearchQuery

Campos:

- `term: str`: obrigatório, trimado, não pode ficar vazio.
- `category: SearchCategory`: padrão `repositories`.
- `page: int`: mínimo 1.
- `per_page: int`: inteiro entre 1 e 100.
- `sort: str | None`: somente quando compatível com a categoria.
- `direction: Literal["asc", "desc"] | None`: direção válida para o par de ordenação.

Validações:

- Termos compostos somente por espaços são rejeitados antes do transporte.
- Página menor que 1 é rejeitada pelo núcleo. Uma página além do limite efetivamente disponível é bloqueada pela camada de navegação, que conhece o total e o limite retornados pelo serviço; `SearchQuery` isoladamente não tenta inferir esse limite.
- Quantidades fora de 1 a 100 são rejeitadas pelo núcleo.
- Ordenação incompatível é rejeitada antes da chamada externa.

## SearchResult

Campos:

- `items: list[SearchItem]`
- `total_count: int`
- `incomplete_results: bool`
- `page: int`
- `per_page: int`

Invariantes:

- Coleção vazia não implica erro nem incompletude.
- `incomplete_results=True` permanece distinguível independentemente de `total_count`.
- O resultado preserva o estado de completude fornecido pelo serviço.

## SearchItem

Interface base opcional:

- `id: str | int | None`
- `name_or_title: str`
- `url: str | None`
- `category: SearchCategory`

Entidades obrigatórias específicas:

### RepositoryItem

`id`, `full_name`, `description | None`, `html_url`, `public_attributes`.

### CodeItem

`name`, `path`, `repository_full_name`, `html_url`.

### CommitItem

`sha`, `message`, `repository_full_name`, `html_url`.

### IssuePullRequestItem

`id`, `number`, `title`, `repository_full_name`, `state`, `item_type` (`issue`/`pull_request`), `html_url`.

### LabelItem

`name`, `description | None`, `repository_full_name`, `html_url`.

### TopicItem

`name`, `description | None`, `display_name | None`, `html_url | None`. A URL é opcional porque a API pode não fornecer uma referência navegável para o tópico.

### UserItem

`login`, `id`, `avatar_url | None`, `html_url`.

Campos externos opcionais não podem invalidar a entidade completa; campos obrigatórios ausentes ou incompatíveis geram `InvalidResponseError`.

## GitWrapperError hierarchy

- `GitWrapperError`
  - `ValidationError`
  - `InvalidSearchSyntaxError`
  - `AuthenticationRequiredError`
  - `InvalidCredentialsError`
  - `PermissionDeniedError`
  - `RateLimitError`
  - `CommunicationError`
  - `TimeoutError`
  - `ServiceUnavailableError`
  - `InvalidResponseError`

Cada classe representa um estado semântico distinto e não expõe payload HTTP bruto, token ou cabeçalhos sensíveis.

## SessionPreferences

- `language: Literal["pt-BR", "en-US"]`, padrão `pt-BR`.
- `theme: Literal["dark", "light"]`, padrão `dark`.

Mantidas no navegador durante a sessão da página. Trocas de idioma ou tema não alteram consulta, página ou resultados.
