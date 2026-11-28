# Contract — Interface web (UI)

**Feature**: `001-gitwrapper-search` | **Version**: 1.0.0

Contrato de apresentação: estrutura, estados, i18n, tema, paginação e acessibilidade. A UI não contém regras de negócio; consome apenas `/api/search` (ver [web-api.md](./web-api.md)).

---

## 1. Estrutura da página

```text
<header class="navbar">                       # FR-013, FR-014
  ├── .brand  "GitWrapper"
  └── .controls
      ├── <select id="language">  pt-BR | en-US
      └── <button id="theme-toggle">  ☀ | ☾
<main>
  ├── <form id="search-form">                 # FR-023, FR-025
  │   ├── <input id="term" required>
  │   ├── <select id="resource"> 8 opções
  │   └── <button type="submit">
  └── <section id="results" hidden>           # FR-028
      ├── <header class="results-header">     # FR-029
      │   ├── <span id="results-total">
      │   └── <button id="clear-results"> ✕ (vermelho, `--color-danger`)
      ├── <hr class="divider">
      ├── <div id="partial-warning" hidden>   # FR-007a
      ├── <p id="form-error" hidden>          # FR-027
      ├── <ul id="results-list">              # FR-031, FR-032
      └── <nav class="pagination">            # FR-035
          ├── <button id="prev-page">
          ├── <span id="page-indicator">      # "Página X de Y"
          └── <button id="next-page">
```

---

## 2. Estados visuais

| Estado | Gatilho | Apresentação | Requisito |
|--------|---------|--------------|-----------|
| `idle` | carga inicial / após limpar | contêiner oculto | FR-030 |
| `loading` | submit válido | itens anteriores visíveis + indicador `loading.searching`; botão de pesquisa desabilitado | FR-040 |
| `success` | 200 com `items.length > 0` | lista + total + paginação | FR-040 |
| `empty` | 200 com `items.length == 0` | mensagem de estado vazio dentro do contêiner | FR-034, EC-05 |
| `error` | resposta de erro | mensagem traduzida por `error_code` | FR-040, FR-041 |

Mapeamento dos estados exigidos por FR-040 para os estados visuais:

| Estado exigido (FR-040) | Estado visual | Chave i18n |
|-------------------------|---------------|------------|
| carregamento | `loading` | `loading.searching` |
| concluída com resultados | `success` | — |
| concluída sem resultados | `empty` | `results.empty` |
| erro de validação | `error` | `error.validation` |
| falha de comunicação | `error` | `error.communication` |
| autenticação necessária | `error` | `error.auth` |
| limite de requisições atingido | `error` | `error.rateLimit` |
| indisponibilidade temporária | `error` | `error.unavailable` |

Mensagens por `error_code` (chaves i18n):

| `error_code` | chave |
|--------------|-------|
| `validation_error` | `error.validation` |
| `search_syntax_error` | `error.syntax` |
| `authentication_required` | `error.auth` |
| `invalid_credentials` | `error.invalidCredentials` |
| `permission_denied` | `error.permission` |
| `rate_limit_exceeded` | `error.rateLimit` |
| `not_found` | `error.notFound` |
| `service_unavailable` | `error.unavailable` |
| `communication_error` | `error.communication` |
| `timeout` | `error.timeout` |
| `invalid_response` | `error.invalidResponse` |
| `invalid_parameter` | `error.invalidParameter` |
| `invalid_resource` | `error.invalidResource` |

---

## 3. Paginação

- `per_page = 5` fixo (FR-031).
- `totalPages = Math.ceil(Math.min(total, 1000) / 5)`; `0` quando `total === 0` (FR-035a, EC-06).
- Indicador: `Página {page} de {totalPages}` / `Page {page} of {totalPages}` (SC-005).
- `prev` desabilitado em `page === 1` (FR-037, EC-18).
- `next` desabilitado em `page >= totalPages` (FR-037, EC-18).
- Nova pesquisa → `page = 1` (FR-026).
- Navegação preserva `term`, `resource`, `language`, `theme` (FR-036).

---

## 4. Internacionalização

- Idiomas: `pt-BR` (padrão) e `en-US` (FR-015).
- Persistência: `sessionStorage["gitwrapper.language"]` (FR-022).
- Aplicação: elementos com `data-i18n` (texto), `data-i18n-placeholder`, `data-i18n-aria-label`, `data-i18n-title`.
- Troca imediata, sem nova consulta, sem alterar resultados/página (FR-016, FR-017, FR-049).
- Dados do GitHub nunca são traduzidos (FR-018).

Chaves mínimas:

```text
app.title, app.subtitle
nav.language, nav.theme.toLight, nav.theme.toDark
form.term.label, form.term.placeholder, form.resource.label, form.submit
form.term.required
resource.repositories, resource.code, resource.commits, resource.issues,
resource.pull_requests, resource.labels, resource.topics, resource.users
results.total, results.clear, results.empty, results.partial
results.state.open, results.state.closed
results.meta.stars, results.meta.forks, results.meta.language
results.avatarFallback
pagination.prev, pagination.next, pagination.pageOf
loading.searching
error.validation, error.syntax, error.auth, error.invalidCredentials,
error.permission, error.rateLimit, error.notFound, error.unavailable,
error.communication, error.timeout, error.invalidResponse,
error.invalidParameter, error.invalidResource
```

`form.term.required` é a mensagem de validação exibida quando o termo está vazio ou só com espaços (FR-027). `results.avatarFallback` é o texto alternativo usado quando `avatar_url` é `null` (FR-033).

---

## 5. Tema

- Atributo `data-theme` em `<html>`: `dark` (padrão) ou `light` (FR-019, FR-045).
- Persistência: `sessionStorage["gitwrapper.theme"]` (FR-022).
- Ícone: sol quando `dark` ativo; lua quando `light` ativo (FR-020).
- Troca imediata, sem recarregar, sem nova consulta (FR-019, FR-049).

### Tokens (FR-045, FR-046)

| Token | Escuro | Claro |
|-------|--------|-------|
| `--color-navbar` | `#010409` | `#F6F8FA` |
| `--color-bg` | `#0D1117` | `#FFFFFF` |
| `--color-surface` | `#151B23` | `#F6F8FA` |
| `--color-text` | `#F0F6FC` | `#1F2328` |
| `--color-text-muted` | `#9198A1` | `#59636E` |
| `--color-accent` | `#238636` | `#1F883D` |
| `--color-neutral` | `#212830` | `#EAEEF2` |
| `--color-border` | `#30363D` | `#D1D9E0` |
| `--color-danger` | `#DA3633` | `#CF222E` |

---

## 6. Acessibilidade e responsividade

| Requisito | Implementação |
|-----------|---------------|
| FR-021 | Controles de idioma/tema com fundo transparente, borda `--color-neutral`, mesma altura e alinhamento |
| FR-020 | Ícone do botão de tema: `☀` quando `data-theme="dark"`, `☾` quando `data-theme="light"` |
| FR-029 | Botão de limpeza com ícone `✕` na cor `--color-danger` |
| FR-048 | Navegação por teclado (Tab/Enter/Esc), `:focus-visible` visível, contraste AA, layout fluido até 320 px sem rolagem horizontal |
| FR-048 | `aria-live="polite"` no contêiner de resultados; `aria-label` nos botões de ícone |
| FR-025 | Enter no campo de termo submete o formulário |
| FR-027 | Termo vazio → mensagem de validação no idioma selecionado, sem requisição |

---

## 7. Concorrência e descarte

| Requisito | Implementação |
|-----------|---------------|
| EC-16, FR-044 | `requestId` incremental; apenas a resposta mais recente é aplicada |
| EC-17, FR-043 | Limpar incrementa `requestId` e aborta a requisição em andamento |
| FR-040 | Botão de pesquisa `disabled` durante `loading` |
| EC-14, EC-15 | Troca de tema/idioma não dispara requisição |
