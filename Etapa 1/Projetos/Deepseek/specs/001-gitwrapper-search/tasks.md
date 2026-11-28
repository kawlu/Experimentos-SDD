---

description: "Task list for GitWrapper — biblioteca de pesquisa GitHub e interface web"
---

# Tasks: GitWrapper — Biblioteca de Pesquisa GitHub e Interface Web de Consulta

**Input**: Design documents from `/specs/001-gitwrapper-search/`

**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [research.md](./research.md), [data-model.md](./data-model.md), [contracts/](./contracts/), [quickstart.md](./quickstart.md)

**Tests**: Incluídos. A constituição (Princípio IV) e o plano exigem testes unitários automatizados com `pytest`, offline, cobrindo sucesso e erro; `research.md` R10 define a estrutura de testes. Os testes de cada história são escritos antes da implementação correspondente.

**Organization**: Tarefas agrupadas por história de usuário para permitir implementação e teste independentes.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Pode rodar em paralelo (arquivos diferentes, sem dependências pendentes)
- **[Story]**: História de usuário (US1–US5)
- Caminhos de arquivo exatos em cada descrição

## Path Conventions

Projeto único com dois pacotes irmãos: `src/gitwrapper/` (núcleo) e `src/gitwrapper_web/` (web); testes em `tests/`. `pytest.ini` define `pythonpath = src`.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Inicialização do projeto e estrutura base

- [X] T001 Criar a estrutura de diretórios e arquivos `__init__.py` vazios conforme o plano: `src/gitwrapper/{http,models,services}/`, `src/gitwrapper_web/{routes,services,templates,static/css,static/js}/`, `tests/{unit/core,unit/web,contract,fixtures/github}/`
- [X] T002 Criar `requirements.txt` na raiz com os pins exatos de `research.md` R9 (runtime núcleo, runtime web e testes), incluindo as dependências transitivas necessárias para a medição de cobertura (`pytest-cov` e suas dependências)
- [X] T003 [P] Criar `pytest.ini` na raiz com `pythonpath = src`, `testpaths = tests`, `addopts = --cov=src --cov-report=term-missing`
- [X] T004 [P] Criar `.env.example` na raiz listando apenas nomes de variáveis (`GITHUB_TOKEN`, `GITWRAPPER_TIMEOUT`, `GITWRAPPER_BASE_URL`, `GITWRAPPER_USER_AGENT`), sem valores reais
- [X] T005 [P] Criar `.gitignore` na raiz cobrindo `.venv/`, `__pycache__/`, `.pytest_cache/`, `.coverage`, `htmlcov/`, `.env`
- [X] T006 [P] Criar `README.md` na raiz com visão geral das duas camadas, instalação e comandos de execução/teste (referenciando `quickstart.md`)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Infraestrutura compartilhada que bloqueia todas as histórias

**⚠️ CRITICAL**: Nenhuma história pode começar antes desta fase

- [X] T007 Implementar enums `ResourceType`, `SortOption` e `SortOrder` em `src/gitwrapper/enums.py` conforme `data-model.md` §1
- [X] T008 Implementar a hierarquia de exceções em `src/gitwrapper/exceptions.py` conforme `data-model.md` §5 (campos `message`, `status_code`, `details`; `ValidationError.field/allowed`; `RateLimitError.retry_after/reset_at` com fuso UTC; `InvalidResponseError.missing_fields`; `AuthenticationError` e `InvalidCredentialsError` como classes distintas; `TimeoutError` e `CommunicationError` como classes distintas; `raise ... from None`)
- [X] T009 Implementar `Settings` em `src/gitwrapper/config.py` lendo `GITHUB_TOKEN`, `GITWRAPPER_TIMEOUT`, `GITWRAPPER_BASE_URL`, `GITWRAPPER_USER_AGENT` conforme `data-model.md` §6, com `token` em `Field(repr=False)`
- [X] T010 Implementar `SearchItem` base e `SearchResult[T]` (imutável, `frozen=True`) em `src/gitwrapper/models/result.py` conforme `data-model.md` §3 e §4
- [X] T011 Implementar `http/transport.py` em `src/gitwrapper/http/transport.py`: `httpx.Client` com `base_url`, `timeout` (padrão 10 s), `User-Agent` e `Authorization: Bearer` quando houver token
- [X] T012 Implementar `http/error_mapper.py` em `src/gitwrapper/http/error_mapper.py` mapeando status/headers e exceções de transporte para a hierarquia própria conforme `research.md` R3 e `contracts/library-api.md` §4, distinguindo 401 sem credenciais (`AuthenticationError`) de 401 com credenciais (`InvalidCredentialsError`), 422 com indicação de sintaxe (`SearchSyntaxError`) de 422 genérico (`ValidationError`), e `httpx.TimeoutException` (`TimeoutError`) de demais `httpx.TransportError` (`CommunicationError`)
- [X] T013 Implementar `services/resource_specs.py` em `src/gitwrapper/services/resource_specs.py` com endpoint, sorts permitidos e parser por recurso conforme `research.md` R1 (incluindo `is:pr` para `pull_requests`)
- [X] T014 Criar `tests/conftest.py` com fixtures compartilhadas: `respx_mock`, `Settings` de teste, `GitHubSearchClient` apontando para `GITWRAPPER_BASE_URL` de teste e `create_app()` com `test_client()`
- [X] T015 [P] Criar payloads JSON de sucesso e erro por recurso em `tests/fixtures/github/` (`repositories.json`, `code.json`, `commits.json`, `issues.json`, `pull_requests.json`, `labels.json`, `topics.json`, `users.json`, `errors.json` com 401 sem credenciais, 401 com credenciais inválidas, 403 rate limit, 403 sem rate limit, 404, 422 de sintaxe, 422 genérico, 429 e 5xx). Depende de T014 (fixtures compartilhadas)
- [X] T016 [P] Criar teste de arquitetura em `tests/unit/core/test_architecture.py` verificando que `src/gitwrapper/` não importa `gitwrapper_web` nem `flask` (Princípio I). Depende de T014

**Checkpoint**: Fundação pronta — histórias podem começar

---

## Phase 3: User Story 2 - Consumir a biblioteca programaticamente (Priority: P1) 🎯 MVP

**Goal**: Núcleo Python importável que executa pesquisas nos oito tipos de recurso, retornando `SearchResult` tipado e erros semânticos, sem servidor web.

**Independent Test**: executar um script que importe apenas `gitwrapper`, realize uma pesquisa válida (mock `respx`) e imprima `total`, `incomplete` e itens, sem iniciar servidor web.

> US2 é implementada antes de US1 porque a interface web consome exclusivamente a API pública do núcleo (FR-042).

### Tests for User Story 2

- [X] T017 [P] [US2] Testes de validação de `SearchQuery` em `tests/unit/core/test_query_validation.py` (termo vazio/só espaços, termo com mais de 256 caracteres, normalização por `strip()`, `page < 1`, `per_page` fora de 1–100, `page * per_page > 1000`, `sort` incompatível, padrões `page=1`/`per_page=30`/`order=desc`)
- [X] T018 [P] [US2] Testes de `resource_specs` em `tests/unit/core/test_resource_specs.py` (endpoint, sorts permitidos, `is:pr` em pull requests)
- [X] T019 [P] [US2] Testes do mapeador de erros em `tests/unit/core/test_error_mapper.py` (401 sem credenciais → `AuthenticationError`, 401 com credenciais → `InvalidCredentialsError`, 403 rate limit, 403 sem rate limit, 404, 422 de sintaxe → `SearchSyntaxError`, 422 genérico → `ValidationError`, 429, 5xx, `httpx.TimeoutException` → `TimeoutError`, `httpx.ConnectError` → `CommunicationError`, JSON inválido). Escrito antes de T012 (TDD)
- [X] T020 [P] [US2] Testes de parsing dos modelos em `tests/unit/core/test_models_parsing.py` (campos obrigatórios ausentes → `InvalidResponseError`; campos opcionais nulos → item válido, EC-13)
- [X] T021 [P] [US2] Testes do cliente em `tests/unit/core/test_client_search.py` (cada método por recurso, `search()` genérico, headers de auth, `close()`/context manager)
- [X] T022 [P] [US2] Testes de limites de paginação em `tests/unit/core/test_pagination_limits.py` (rejeição de página além de 1000, `len(items) <= per_page`)
- [X] T023 [P] [US2] Testes de autenticação e configuração em `tests/unit/core/test_auth_and_settings.py` (token explícito > env, ausência de token permite consulta pública, timeout padrão 10 s, `repr` sem token)
- [X] T024 [P] [US2] Teste de contrato da biblioteca em `tests/contract/test_library_contract.py` (forma de `SearchResult` e de cada item por recurso conforme `contracts/library-api.md` §3; `__all__` contém exatamente os nomes de `contracts/library-api.md` §1, incluindo `InvalidCredentialsError`)
- [X] T024a [P] [US2] Teste de desempenho do núcleo em `tests/unit/core/test_client_performance.py` medindo o overhead do cliente sobre a chamada HTTP mockada e garantindo que o tempo de resposta do núcleo não introduz atraso perceptível (SC-001)

### Implementation for User Story 2

- [X] T025 [US2] Implementar `SearchQuery` em `src/gitwrapper/models/query.py` com validações de `data-model.md` §2 (`term` com `strip()` não vazio e ≤ 256; `page` padrão 1; `per_page` padrão 30; `sort`/`order`)
- [X] T026 [US2] Implementar `RepositoryItem` e `CodeItem` em `src/gitwrapper/models/items.py` conforme `data-model.md` §4.1 e §4.2
- [X] T027 [US2] Implementar `CommitItem` e `IssueItem` em `src/gitwrapper/models/items.py` conforme `data-model.md` §4.3 e §4.4 (mesmo arquivo de T026 — executar após T026)
- [X] T028 [US2] Implementar `LabelItem`, `TopicItem` e `UserItem` em `src/gitwrapper/models/items.py` conforme `data-model.md` §4.5, §4.6 e §4.7 (mesmo arquivo de T026/T027 — executar após T027)
- [X] T029 [US2] Implementar `services/search_service.py` em `src/gitwrapper/services/search_service.py` orquestrando validação → montagem de parâmetros → HTTP → mapeamento de erro → parsing em `SearchResult[T]`
- [X] T030 [US2] Implementar `GitHubSearchClient` em `src/gitwrapper/client.py` com `search()`, os oito métodos `search_*`, `close()` e context manager conforme `contracts/library-api.md` §2
- [X] T031 [US2] Exportar a superfície pública em `src/gitwrapper/__init__.py` com `__all__` exatamente conforme `contracts/library-api.md` §1
- [X] T032 [US2] Rodar `python -m pytest tests/unit/core tests/contract/test_library_contract.py` e corrigir falhas até a suíte passar offline

**Checkpoint**: Núcleo funcional e testável independentemente (MVP da biblioteca)

---

## Phase 4: User Story 1 - Pesquisar recursos públicos pela interface web (Priority: P1) 🎯 MVP

**Goal**: Página web que pesquisa recursos, exibe até 5 resultados por página com total, links e estado vazio, consumindo apenas `/api/search`.

**Independent Test**: abrir a aplicação, submeter um termo válido sem escolher tipo e verificar que repositórios são listados com total, links e paginação de até 5 itens.

### Tests for User Story 1

- [X] T033 [P] [US1] Testes da rota de página em `tests/unit/web/test_routes_pages.py` (`GET /` retorna 200 e `text/html`)
- [X] T034 [P] [US1] Testes da rota de API em `tests/unit/web/test_routes_api.py` (sucesso, `type` padrão `repositories`, `page=abc` → `invalid_parameter`, `type` desconhecido → `invalid_resource`, `per_page` sempre 5, `total_pages` conforme `0` quando `total=0` e `ceil(min(total,1000)/5)` caso contrário, `invalid_credentials` → 401, `rate_limit_exceeded` → 429). Arquivo compartilhado com T052 — T052 acrescenta casos ao mesmo arquivo
- [X] T035 [P] [US1] Testes dos serializadores em `tests/unit/web/test_serializers.py` (cada `ItemView` por recurso, `meta` formatado, campos opcionais `null`)
- [X] T036 [P] [US1] Teste de contrato do endpoint em `tests/contract/test_web_api_contract.py` (forma do JSON de sucesso e de erro conforme `contracts/web-api.md` §2)

### Implementation for User Story 1

- [X] T037 [US1] Implementar `create_app()` em `src/gitwrapper_web/app.py` e `src/gitwrapper_web/__init__.py` registrando rotas e configuração
- [X] T038 [P] [US1] Implementar `routes/pages.py` em `src/gitwrapper_web/routes/pages.py` servindo `templates/index.html`
- [X] T039 [US1] Implementar `services/search_service.py` em `src/gitwrapper_web/services/search_service.py` como único ponto de import do núcleo, convertendo `SearchRequestParams` (`data-model.md` §7.1) em `SearchQuery` com `per_page=5`
- [X] T040 [US1] Implementar `serializers.py` em `src/gitwrapper_web/serializers.py` convertendo `SearchResult` em `SearchResponse`/`ItemView` (`data-model.md` §7.2), incluindo `total_pages = 0` quando `total == 0` e `ceil(min(total,1000)/5)` caso contrário
- [X] T041 [US1] Implementar `error_codes.py` em `src/gitwrapper_web/error_codes.py` mapeando exceções do núcleo para `error_code` + HTTP status (`data-model.md` §7.3)
- [X] T042 [US1] Implementar `routes/api.py` em `src/gitwrapper_web/routes/api.py` (`GET /api/search`) com `Content-Type: application/json; charset=utf-8` e `Cache-Control: no-store`
- [X] T043 [US1] Criar `templates/index.html` em `src/gitwrapper_web/templates/index.html` com a estrutura de `contracts/ui-contract.md` §1 (navbar, formulário com 8 opções e repositórios como padrão, contêiner de resultados oculto, parágrafo de erro de validação do termo)
- [X] T044 [P] [US1] Criar `static/css/tokens.css` em `src/gitwrapper_web/static/css/tokens.css` com os tokens de tema escuro/claro de `contracts/ui-contract.md` §5
- [X] T045 [P] [US1] Criar `static/css/app.css` em `src/gitwrapper_web/static/css/app.css` com layout, contêiner de resultados, itens, estados e responsividade até 320 px sem rolagem horizontal
- [X] T046 [US1] Implementar `static/js/state.js` em `src/gitwrapper_web/static/js/state.js` com o estado de `data-model.md` §8 e suas transições
- [X] T047 [US1] Implementar `static/js/api.js` em `src/gitwrapper_web/static/js/api.js` com `fetch` para `/api/search` e `AbortController` (cancelamento de requisição em andamento); o descarte por `requestId` é implementado em `static/js/state.js` (T046) e consumido por `static/js/app.js` (T049)
- [X] T048 [US1] Implementar `static/js/render.js` em `src/gitwrapper_web/static/js/render.js` renderizando total, itens (título, link, informações por categoria de FR-033, incluindo fallback de avatar), estado vazio e aviso de resultados parciais
- [X] T049 [US1] Implementar `static/js/app.js` em `src/gitwrapper_web/static/js/app.js` orquestrando submit (botão e Enter), validação de termo vazio sem requisição, estados de carregamento (incluindo o texto `loading.searching`) e descarte de respostas por `requestId`
- [X] T050 [US1] Implementar `src/gitwrapper_web/__main__.py` iniciando o servidor em `127.0.0.1:5000`
- [X] T051 [US1] Rodar `python -m pytest tests/unit/web tests/contract/test_web_api_contract.py` e validar manualmente os cenários V1–V3 e V16 do `quickstart.md`
**Checkpoint**: US1 e US2 funcionais independentemente (MVP completo)

---

## Phase 5: User Story 3 - Navegar entre páginas de resultados (Priority: P2)

**Goal**: Paginação de 5 itens com "Página X de Y", controles desabilitados nos limites e respeito ao teto de 1000 resultados.

**Independent Test**: executar uma pesquisa com mais de 5 resultados, avançar e retornar páginas e verificar no máximo 5 itens por página, indicador de página e critérios preservados.

### Tests for User Story 3

- [X] T052 [P] [US3] Testes de cálculo de `total_pages` e limites em `tests/unit/web/test_routes_api.py` (`total=0` → 0; `total=5` → 1; `total=6` → 2; `total=5000` → 200; página além do limite → `validation_error`). Arquivo compartilhado com T034 — executar após T034

### Implementation for User Story 3

- [X] T053 [US3] Implementar controles de paginação em `static/js/render.js` (`prev`/`next`, indicador "Página X de Y", desabilitação em `page === 1` e `page >= totalPages`, sem renderizar controles quando `totalPages === 0`)
- [X] T054 [US3] Implementar navegação de página em `static/js/app.js` preservando `term`, `resource`, `language` e `theme`, sem solicitar páginas além de `totalPages` (EC-18) e sem duplicar itens entre páginas consecutivas (FR-039)
- [X] T055 [US3] Adicionar estilos de paginação em `static/css/app.css` e chaves `pagination.*` em `static/js/i18n.js` (criado em T057; se T055 for executada antes, criar o arquivo com apenas as chaves `pagination.*` e completá-lo em T057)
- [X] T056 [US3] Validar manualmente os cenários V4 e V13 do `quickstart.md` e rodar `python -m pytest tests/unit/web`

**Checkpoint**: US1, US2 e US3 funcionais

---

## Phase 6: User Story 4 - Alternar idioma e tema sem perder o estado (Priority: P2)

**Goal**: Alternância imediata entre pt-BR/en-US e tema escuro/claro, preservando resultados, filtros e página, com preferências na sessão.

**Independent Test**: com resultados exibidos, alternar idioma e tema e verificar que todos os textos mudam, os dados do GitHub permanecem e página/resultados são preservados.

### Implementation for User Story 4

- [X] T057 [US4] Implementar `static/js/i18n.js` em `src/gitwrapper_web/static/js/i18n.js` com dicionários pt-BR/en-US, `t(key, params)` e aplicação via `data-i18n`, `data-i18n-placeholder`, `data-i18n-aria-label`, `data-i18n-title` (todas as chaves de `contracts/ui-contract.md` §4, incluindo `results.partial`, `form.term.required`, `results.avatarFallback`, `loading.searching` e `error.invalidCredentials`)
- [X] T058 [US4] Implementar `static/js/theme.js` em `src/gitwrapper_web/static/js/theme.js` alternando `data-theme` em `<html>` e o ícone sol/lua (sol em `dark`, lua em `light`)
- [X] T059 [US4] Persistir e restaurar `sessionStorage["gitwrapper.language"]` e `sessionStorage["gitwrapper.theme"]` em `static/js/app.js`, com padrões `pt-BR` e `dark`
- [X] T060 [US4] Garantir que troca de idioma/tema não dispare requisição nem altere `status`, `items` ou `page` em `static/js/state.js` e `static/js/app.js`
- [X] T061 [US4] Adicionar estilos dos controles de idioma/tema (fundo transparente, borda `--color-neutral`, `:focus-visible`) em `static/css/app.css`
- [X] T062 [US4] Validar manualmente os cenários V5, V6, V10, V11 e V12 do `quickstart.md` e verificar que nenhuma chave i18n está ausente em `pt-BR` ou `en-US` (SC-009)

**Checkpoint**: US1–US4 funcionais

---

## Phase 7: User Story 5 - Limpar resultados e tratar falhas com clareza (Priority: P3)

**Goal**: Limpeza de resultados preservando termo/categoria, descarte de respostas tardias e mensagens traduzidas por `error_code`.

**Independent Test**: executar uma pesquisa, limpar os resultados e verificar que o contêiner desaparece, a paginação reinicia e termo/categoria permanecem; simular falhas e verificar mensagens específicas.

### Tests for User Story 5

- [X] T063 [P] [US5] Testes de mapeamento exceção → `error_code`/HTTP em `tests/unit/web/test_error_codes.py` (todas as linhas de `data-model.md` §7.3)

### Implementation for User Story 5

- [X] T064 [US5] Implementar limpeza de resultados em `static/js/app.js` e `static/js/state.js` (ocultar contêiner, reiniciar paginação, preservar termo/categoria, incrementar `requestId` e abortar requisição via `AbortController` de `static/js/api.js`)
- [X] T065 [US5] Implementar renderização de erros por `error_code` em `static/js/render.js` usando as chaves `error.*` de `contracts/ui-contract.md` §2 (incluindo `error.invalidCredentials`)
- [X] T066 [US5] Adicionar estilos do botão de limpeza (ícone ✕ na cor `--color-danger`) e do estado de erro em `static/css/app.css`
- [X] T067 [US5] Validar manualmente os cenários V7, V8, V9, V14 e V15 do `quickstart.md` e rodar `python -m pytest tests/unit/web`

**Checkpoint**: Todas as histórias funcionais independentemente

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Melhorias que afetam múltiplas histórias

- [X] T068 [P] Revisar acessibilidade e responsividade em `templates/index.html` e `static/css/app.css` (`aria-live="polite"`, `aria-label` em botões de ícone, contraste AA, foco visível, layout sem rolagem horizontal em 320 px, ícone de tema correto por tema ativo, dimensões e alinhamento consistentes dos controles de idioma/tema)
- [X] T069 [P] Revisar sanitização de mensagens de erro em `src/gitwrapper/http/error_mapper.py` e `src/gitwrapper_web/error_codes.py` (sem token, URL interna ou stack trace)
- [X] T070 [P] Atualizar `README.md` com estrutura final, comandos e limitações conhecidas
- [X] T071 Executar `python -m pytest` completo (configurado por `pytest.ini`) e garantir 100% de sucesso sem rede, confirmando que as dependências de cobertura de `requirements.txt` (R9) estão instaladas
- [X] T072 Executar a validação do `quickstart.md` (seções 5–9) em ambiente limpo e registrar resultados

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: sem dependências
- **Foundational (Phase 2)**: depende do Setup — BLOQUEIA todas as histórias
- **US2 (Phase 3)**: depende da Foundational; deve preceder US1 (a web consome o núcleo)
- **US1 (Phase 4)**: depende da Foundational e de US2
- **US3 (Phase 5)**: depende de US1
- **US4 (Phase 6)**: depende de US1 (estrutura da página)
- **US5 (Phase 7)**: depende de US1 e US3 (paginação a reiniciar)
- **Polish (Phase 8)**: depende de todas as histórias desejadas

### User Story Dependencies

- **US2 (P1)**: independente após a Foundational
- **US1 (P1)**: depende de US2 (API pública do núcleo)
- **US3 (P2)**: depende de US1
- **US4 (P2)**: depende de US1; independente de US3
- **US5 (P3)**: depende de US1 e US3

### Within Each User Story

- Testes escritos e falhando antes da implementação
- Modelos antes de serviços; serviços antes de rotas/UI
- Núcleo antes da camada web

### Parallel Opportunities

- T003–T006 (Setup) em paralelo
- T015–T016 (Foundational) em paralelo
- T017–T024a (testes de US2) em paralelo
- T026–T028 (itens por recurso) são sequenciais: compartilham `src/gitwrapper/models/items.py`
- T033–T036 (testes de US1) em paralelo
- T044–T045 (CSS) em paralelo
- US3 e US4 podem ser desenvolvidas em paralelo após US1

---

## Parallel Example: User Story 2

```bash
# Testes do núcleo em paralelo:
Task: "Testes de validação de SearchQuery em tests/unit/core/test_query_validation.py"
Task: "Testes do mapeador de erros em tests/unit/core/test_error_mapper.py"
Task: "Testes de parsing dos modelos em tests/unit/core/test_models_parsing.py"

# Modelos de itens (sequenciais — mesmo arquivo src/gitwrapper/models/items.py):
Task: "Implementar RepositoryItem e CodeItem em src/gitwrapper/models/items.py"
Task: "Implementar CommitItem e IssueItem em src/gitwrapper/models/items.py"
Task: "Implementar LabelItem, TopicItem e UserItem em src/gitwrapper/models/items.py"
```

---

## Implementation Strategy

### MVP First (US2 + US1)

1. Completar Phase 1: Setup
2. Completar Phase 2: Foundational (bloqueia tudo)
3. Completar Phase 3: US2 (núcleo)
4. Completar Phase 4: US1 (interface web)
5. **PARAR e VALIDAR**: cenários V1–V3 e V16 do `quickstart.md`

### Incremental Delivery

1. Setup + Foundational → fundação pronta
2. US2 → núcleo testável → entrega da biblioteca
3. US1 → interface funcional → MVP completo
4. US3 → paginação
5. US4 → idioma e tema
6. US5 → limpeza e erros
7. Polish → acessibilidade, documentação e validação final

---

## Notes

- [P] = arquivos diferentes, sem dependências pendentes
- Testes devem falhar antes da implementação correspondente
- Nenhum teste acessa a rede (Princípio IV)
- Commit após cada tarefa ou grupo lógico
- Parar em cada checkpoint para validar a história independentemente
