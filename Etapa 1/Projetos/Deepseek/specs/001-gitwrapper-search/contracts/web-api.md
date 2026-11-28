# Contract — Endpoint interno da aplicação web

**Feature**: `001-gitwrapper-search` | **Version**: 1.0.0

A aplicação web expõe apenas dois endpoints. Ambos consomem o núcleo exclusivamente por sua API pública (FR-042).

---

## 1. `GET /`

Retorna `text/html` com a página única (`index.html`). Sem parâmetros. Sem estado no servidor.

---

## 2. `GET /api/search`

### 2.1 Parâmetros de query

| Nome | Tipo | Obrigatório | Padrão | Observação |
|------|------|-------------|--------|------------|
| `q` | string | sim | — | termo; validado pelo núcleo (não vazio, ≤ 256 caracteres) |
| `type` | string | não | `repositories` | um de `repositories`, `code`, `commits`, `issues`, `pull_requests`, `labels`, `topics`, `users` |
| `page` | integer | não | `1` | repassado ao núcleo |
| `sort` | string | não | — | repassado ao núcleo |
| `order` | string | não | `desc` | `asc` ou `desc` |

A web **não** valida regras de domínio (termo vazio, faixa de página, compatibilidade de `sort`): essas validações pertencem ao núcleo e seus erros são traduzidos em `error_code`.

### 2.2 Resposta de sucesso — `200 OK`

```json
{
  "total": 1234,
  "incomplete": false,
  "page": 1,
  "per_page": 5,
  "total_pages": 200,
  "resource": "repositories",
  "items": [
    {
      "id": "123456",
      "title": "encode/httpx",
      "url": "https://github.com/encode/httpx",
      "kind": "repositories",
      "subtitle": "encode/httpx",
      "description": "A next generation HTTP client for Python.",
      "meta": ["stars: 13000", "forks: 900", "language: Python"],
      "state": null,
      "avatar_url": null
    }
  ]
}
```

**Regras**:
- `per_page` é sempre `5` (FR-031).
- `total_pages = 0` quando `total == 0`; caso contrário `ceil(min(total, 1000) / 5)` (FR-035a, EC-06).
- `items` tem no máximo 5 elementos; `[]` quando não há resultados (EC-05, EC-19).
- `incomplete: true` acompanha os itens recebidos (FR-007a, EC-07).
- `meta` contém pares já formatados para exibição; a UI apenas os renderiza.
- `subtitle`, `description`, `state`, `avatar_url` podem ser `null` (EC-13).

### 2.3 Resposta de erro

```json
{
  "error_code": "rate_limit_exceeded",
  "message": "GitHub rate limit exceeded.",
  "details": { "retry_after": 60 }
}
```

| `error_code` | HTTP | Origem |
|--------------|------|--------|
| `validation_error` | 400 | `ValidationError` do núcleo |
| `search_syntax_error` | 400 | `SearchSyntaxError` |
| `authentication_required` | 401 | `AuthenticationError` |
| `invalid_credentials` | 401 | `InvalidCredentialsError` |
| `permission_denied` | 403 | `PermissionDeniedError` |
| `rate_limit_exceeded` | 429 | `RateLimitError` (sempre 429 na web, mesmo quando o GitHub responde 403 com rate limit esgotado) |
| `not_found` | 404 | `ResourceNotFoundError` |
| `service_unavailable` | 503 | `ServiceUnavailableError` |
| `communication_error` | 502 | `CommunicationError` |
| `timeout` | 504 | `TimeoutError` |
| `invalid_response` | 502 | `InvalidResponseError` |
| `invalid_parameter` | 400 | parâmetro malformado na web (ex.: `page=abc`) |
| `invalid_resource` | 400 | `type` desconhecido |

**Segurança**: `message` nunca contém token, URL interna, stack trace ou corpo bruto da resposta do GitHub (Princípio III).

### 2.4 Cabeçalhos

| Cabeçalho | Valor |
|-----------|-------|
| `Content-Type` | `application/json; charset=utf-8` |
| `Cache-Control` | `no-store` |

---

## 3. Garantias de comportamento

| Requisito | Garantia |
|-----------|----------|
| FR-042 | Nenhuma rota importa `httpx` nem monta URLs do GitHub |
| FR-026 | A UI sempre envia `page=1` em nova pesquisa |
| FR-043/FR-044 | Descarte de respostas tardias é responsabilidade do cliente JS (`requestId` + `AbortController`) |
| FR-038 | Páginas além de `total_pages` não são solicitadas pela UI |
| FR-011a | Nenhum retry automático no servidor |
