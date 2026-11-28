# Library Public Contract

## Public module

O consumidor importa `GitWrapperClient` e os modelos públicos de `gitwrapper`. O núcleo pode ser usado sem importar ou iniciar `web`.

```python
client = GitWrapperClient()
result = client.search(
    term="python",
    category="repositories",
    page=1,
    per_page=100,
)
```

Todos os parâmetros públicos serão tipados. A assinatura efetiva será definida na implementação sem perder os tipos descritos nesta etapa.

## Search operations

- `search_repositories(query: SearchQuery) -> SearchResult`
- `search_code(query: SearchQuery) -> SearchResult`
- `search_commits(query: SearchQuery) -> SearchResult`
- `search_issues_and_pull_requests(query: SearchQuery) -> SearchResult`
- `search_labels(query: SearchQuery) -> SearchResult`
- `search_topics(query: SearchQuery) -> SearchResult`
- `search_users(query: SearchQuery) -> SearchResult`
- `search(query: SearchQuery) -> SearchResult`

`SearchQuery.category` escolhe a operação correspondente em `search()`.

## Output shape

```text
SearchResult
  items: SearchItem[]
  total_count: integer
  incomplete_results: boolean
  page: integer
  per_page: integer
```

Cada item preserva o contrato da categoria descrito em `data-model.md`.

## Error contract

Todas as falhas semânticas derivam de `GitWrapperError`. O consumidor pode distinguir validação, sintaxe, autenticação, permissão, limite, timeout, comunicação, indisponibilidade e resposta incompatível sem depender de exceções HTTP.

Exceções `httpx` não serão expostas.

## Authentication contract

O cliente lê `GITHUB_TOKEN` do ambiente. Nenhum método público solicita ou recebe credencial por argumento ou interface web. Operações públicas continuam disponíveis sem token.

## Pagination contract

- `page >= 1`
- `1 <= per_page <= 100`
- Nenhum retry
- `total_count` e `incomplete_results` permanecem disponíveis
- Navegação além do limite efetivo da API é responsabilidade da apresentação, com base no menor valor entre o total e `service_navigation_limit`, informado ou configurado para a consulta
