# Web Contract

A interface web usa Flask para servir a página e uma rota JSON fina. A rota transforma entrada HTTP em `SearchQuery`, chama exclusivamente `GitWrapperClient` e traduz exceções semânticas em estados localizados.

## `GET /`

Retorna o shell responsivo da aplicação.

Estado inicial:

- idioma `pt-BR`
- tema `dark`
- contêiner de resultados oculto
- repositórios como categoria padrão

## `POST /api/search`

Entrada:

```json
{
  "term": "string",
  "category": "repositories",
  "page": 1,
  "per_page": 5
}
```

Os únicos valores aceitos de categoria são `repositories`, `code`, `commits`, `issues_pull_requests`, `labels`, `topics` e `users`.

Sucesso:

```json
{
  "items": [],
  "total_count": 0,
  "incomplete_results": false,
  "page": 1,
  "per_page": 5,
  "last_navigable_item": 0
}
```

Estados de erro são representados por campos normalizados pelo backend, sem detalhes internos ou credenciais:

- `validation`
- `invalid_syntax`
- `authentication_required`
- `invalid_credentials`
- `permission_denied`
- `rate_limit`
- `timeout`
- `communication`
- `service_unavailable`
- `invalid_response`

## UI behavior contract

- Pesquisa por botão ou Enter inicia na página 1.
- Resultados são limitados visualmente a 5 itens.
- O cabeçalho mostra total à esquerda e X vermelho à direita.
- Linha divisória separa cabeçalho e lista.
- Botão anterior/próximo respeita página atual e último item navegável.
- Limpar oculta o contêiner, reinicia paginação e preserva formulário.
- Idioma e tema são atualizados sem recarregar e não alteram o estado da consulta.
- Respostas antigas são descartadas por um identificador de pesquisa e limpeza cancela a atualização tardia.
