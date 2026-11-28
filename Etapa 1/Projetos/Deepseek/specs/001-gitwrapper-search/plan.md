# Implementation Plan: GitWrapper — Biblioteca de Pesquisa GitHub e Interface Web de Consulta

**Branch**: `001-gitwrapper-search` | **Date**: 2026-11-22 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-gitwrapper-search/spec.md` (consolidada após clarificação) e [constituição do projeto](../../.specify/memory/constitution.md) v1.0.0.

## Summary

O GitWrapper é composto por duas camadas independentes:

1. **Núcleo (biblioteca Python `gitwrapper`)**: cliente síncrono da GitHub REST API (módulo Search) que expõe oito operações de pesquisa tipadas (repositórios, código, commits, issues, pull requests, labels, tópicos e usuários), com contratos de entrada/saída em `pydantic` v2, paginação/ordenação validadas por recurso, autenticação opcional por variável de ambiente, timeout configurável (padrão 10 s) e uma hierarquia própria de exceções semânticas. Não importa nada da camada web.
2. **Aplicação web (`gitwrapper_web`, Flask)**: interface minimalista inspirada no GitHub que consome **exclusivamente** a API pública do núcleo por meio de um endpoint JSON interno (`/api/search`). Toda a apresentação (tema, i18n, paginação de 5 itens, estados de carregamento/erro/vazio) vive em HTML/CSS/JS nativo, sem frameworks frontend nem build Node.js.

A abordagem técnica prioriza: separação estrita núcleo/apresentação, validação única no núcleo (a web não revalida regras de negócio), mapeamento determinístico de falhas HTTP → exceções → códigos de erro → mensagens i18n, e testes 100% offline com `respx` (mock de transporte `httpx`) mais testes de rota Flask com o núcleo substituído por dublês.

## Technical Context

**Language/Version**: Python 3.11+ (desenvolvido e validado em 3.11 e 3.14; sem uso de sintaxe acima de 3.11)

**Primary Dependencies**:
- Núcleo: `httpx==0.28.1`, `pydantic==2.14.4`
- Web: `flask==3.1.3` (Jinja2 vem como dependência do Flask e é usada apenas para servir o template estático)
- Testes: `pytest==9.2.0`, `pytest-cov==7.1.0`, `respx==0.23.1`
- Frontend: nenhuma dependência (HTML/CSS/JS nativo)

**Storage**: N/A — sem persistência; preferências de idioma/tema apenas em `sessionStorage` do navegador (FR-022)

**Testing**: `pytest` + `pytest-cov`; mocks HTTP com `respx` (intercepta o transporte do `httpx`); `flask.test_client()` para rotas; sem rede externa

**Target Platform**: Servidor local/desktop (Windows, Linux, macOS) com navegador moderno; biblioteca importável em qualquer ambiente Python 3.11+

**Project Type**: Biblioteca + aplicação web (duas camadas no mesmo repositório, sem monorepo de pacotes)

**Performance Goals**: resposta da interface < 30 s ponta a ponta (SC-001), dominada pela latência do GitHub; overhead local (validação + serialização) < 50 ms por requisição; timeout HTTP padrão de 10 s por requisição (FR-011b)

**Constraints**:
- Sem chamadas reais ao GitHub nos testes (Princípio IV)
- Credenciais apenas via variáveis de ambiente (`GITHUB_TOKEN`), nunca na interface (FR-042, Princípio III)
- Limite de navegação de 1000 resultados por consulta (EC-06, FR-035a)
- Sem retry automático em rate limit (FR-011a)
- Sem frameworks frontend nem Node.js (Princípio II)
- Dependências com versões explícitas em `requirements.txt` (diretriz 7)

**Scale/Scope**: 7 tipos de recurso × 1 operação de pesquisa cada; 1 página web; ~15 módulos Python; ~20 arquivos de teste; 2 idiomas; 2 temas

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Princípio | Portão | Status | Evidência no plano |
|-----------|--------|--------|--------------------|
| I. Separação de Responsabilidades e Independência do Núcleo | Núcleo importável sem web; web só usa API pública; sem importação cruzada | PASS | `src/gitwrapper/` não importa `gitwrapper_web`; `gitwrapper_web/services/search_service.py` é o único ponto que importa o núcleo; teste de arquitetura verifica ausência de imports proibidos |
| II. Stack Tecnológica Obrigatória | Python 3.11+, httpx, pydantic v2, servidor leve, frontend nativo, anotações de tipo | PASS | Dependências fixadas; `respx` é auxiliar de teste justificado em research.md; nenhuma dependência frontend |
| III. Resiliência, Segurança e Tratamento de Erros | Exceções próprias, sem vazamento de `httpx`, mensagens seguras, token só por env | PASS | Hierarquia `GitWrapperError` + mapeador HTTP; sanitização de mensagens; `Settings` lê `GITHUB_TOKEN` do ambiente |
| IV. Qualidade e Verificabilidade | Testes unitários offline, sucesso e erro, contratos testáveis sem web | PASS | `respx` para HTTP; testes de contrato do núcleo independentes; testes de rota com dublês |
| V. Governança e Rastreabilidade SDD | Spec → plano → tarefas; rastreabilidade | PASS | Este plano referencia FR/EC/SC; `tasks.md` será gerado na próxima etapa |

**Resultado do portão**: PASS — nenhuma violação de princípio; a única exceção registrada em `Complexity Tracking` é a verificação manual de requisitos exclusivamente visuais.

## Project Structure

### Documentation (this feature)

```text
specs/001-gitwrapper-search/
├── plan.md              # Este arquivo
├── research.md          # Fase 0 — decisões e alternativas
├── data-model.md        # Fase 1 — entidades, validações, mapeamentos
├── quickstart.md        # Fase 1 — setup, execução e validação
├── contracts/           # Fase 1 — contratos públicos
│   ├── library-api.md   # API pública do núcleo (Python)
│   ├── web-api.md       # Endpoint JSON interno da web
│   └── ui-contract.md   # Contrato de UI (estados, i18n, tema, paginação)
├── checklists/
│   └── requirements.md
└── tasks.md             # Fase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
src/
├── gitwrapper/                     # NÚCLEO — sem dependência da web
│   ├── __init__.py                 # API pública (re-exports)
│   ├── client.py                   # GitHubSearchClient (fachada síncrona)
│   ├── config.py                   # Settings: token, base_url, timeout, user_agent
│   ├── enums.py                    # ResourceType, SortOption, SortOrder
│   ├── exceptions.py               # Hierarquia GitWrapperError
│   ├── http/
│   │   ├── __init__.py
│   │   ├── transport.py            # httpx.Client, headers, timeout, auth
│   │   └── error_mapper.py         # HTTP status/headers → exceções semânticas
│   ├── models/
│   │   ├── __init__.py
│   │   ├── query.py                # SearchQuery (validação de entrada)
│   │   ├── result.py               # SearchResult[T], SearchItem (base)
│   │   └── items.py                # RepositoryItem, CodeItem, CommitItem, ...
│   └── services/
│       ├── __init__.py
│       ├── search_service.py       # Orquestra validação → HTTP → parse
│       └── resource_specs.py       # Metadados por recurso (endpoint, sorts, parser)
└── gitwrapper_web/                 # APRESENTAÇÃO — consome só a API pública
    ├── __init__.py                 # create_app()
    ├── __main__.py                 # Ponto de entrada: python -m gitwrapper_web
    ├── app.py                      # Factory Flask, registro de rotas
    ├── routes/
    │   ├── __init__.py
    │   ├── pages.py                # GET /
    │   └── api.py                  # GET /api/search
    ├── services/
    │   ├── __init__.py
    │   └── search_service.py       # Único ponto de import do núcleo
    ├── serializers.py              # SearchResult → JSON de apresentação
    ├── error_codes.py              # Exceção → código estável para i18n
    ├── templates/
    │   └── index.html
    └── static/
        ├── css/
        │   ├── tokens.css          # Variáveis de tema (escuro/claro)
        │   └── app.css             # Layout, componentes, responsividade
        └── js/
            ├── app.js              # Bootstrap e orquestração
            ├── api.js              # fetch + AbortController + descarte de respostas tardias
            ├── state.js            # Estado da UI (termo, tipo, página, resultados)
            ├── render.js           # Renderização do contêiner, itens e paginação
            ├── i18n.js             # Dicionários pt-BR/en-US e aplicação
            └── theme.js            # Alternância de tema e ícones

tests/
├── conftest.py                     # Fixtures compartilhadas (respx, clientes, app)
├── fixtures/
│   └── github/                     # Payloads JSON por recurso (sucesso e erro)
├── unit/
│   ├── core/
│   │   ├── test_query_validation.py
│   │   ├── test_resource_specs.py
│   │   ├── test_error_mapper.py
│   │   ├── test_models_parsing.py
│   │   ├── test_client_search.py
│   │   ├── test_pagination_limits.py
│   │   ├── test_auth_and_settings.py
│   │   └── test_architecture.py    # Núcleo não importa web
│   └── web/
│       ├── test_routes_pages.py
│       ├── test_routes_api.py
│       ├── test_serializers.py
│       └── test_error_codes.py
└── contract/
    ├── test_library_contract.py    # Forma de SearchResult por recurso
    └── test_web_api_contract.py    # Forma do JSON de /api/search

requirements.txt
.env.example
.gitignore
pytest.ini
README.md
```

**Structure Decision**: projeto único com dois pacotes irmãos em `src/` (`gitwrapper` e `gitwrapper_web`). A separação física em pacotes distintos, sem dependência de `gitwrapper_web` no núcleo, materializa o Princípio I e permite testar o núcleo isoladamente. Não se adota layout `backend/`+`frontend/` porque o frontend é estático servido pelo Flask, sem build próprio. `gitwrapper_web/__main__.py` habilita `python -m gitwrapper_web` sem exigir o comando `flask` no PATH.

## Camadas e Fluxo de Dados

```mermaid
flowchart LR
    U[Usuário / Navegador] -->|HTML/CSS/JS| W[gitwrapper_web]
    W -->|GET /api/search| R[routes/api.py]
    R --> S[services/search_service.py]
    S -->|SearchQuery| C[gitwrapper.GitHubSearchClient]
    C --> V[Validação pydantic]
    V --> H[http/transport.py httpx]
    H -->|HTTPS| G[(GitHub REST API /search)]
    G --> H
    H --> E[error_mapper]
    E -->|exceção tipada| C
    C -->|SearchResult| S
    S -->|JSON + error_code| R
    R --> W
    W -->|render| U
```

Regras de fluxo:
- A web **nunca** chama `httpx` nem monta URLs do GitHub.
- A web **nunca** revalida termo/página/ordenação: envia os parâmetros ao núcleo e traduz a exceção recebida em `error_code` + HTTP status.
- O núcleo **nunca** conhece idioma, tema ou paginação de 5 itens (essa é uma regra de apresentação derivada de `total`).

## Decisões Arquiteturais (resumo; detalhes em research.md)

| # | Decisão | Justificativa |
|---|---------|---------------|
| D1 | Cliente síncrono (`httpx.Client`) | Flask é síncrono; evita `asyncio` na web e mantém a API simples para scripts (FR-012) |
| D2 | Um método público por recurso + `search()` genérico | Tipagem explícita por recurso e extensibilidade sem duplicar lógica |
| D3 | `SearchResult[T]` genérico com `items: list[T]` | Contrato consistente (FR-005) com itens tipados por recurso (FR-006) |
| D4 | `resource_specs` como tabela de metadados | Centraliza endpoint, sorts permitidos e parser; evita `if/elif` espalhado |
| D5 | Mapeamento HTTP → exceção em módulo dedicado | Testável isoladamente; garante que `httpx.HTTPError` não vaze (Princípio III) |
| D6 | Endpoint JSON interno `/api/search` | Mantém a lógica de apresentação no JS e a web como consumidora fina do núcleo |
| D7 | `AbortController` + contador de requisição | Atende EC-16, EC-17, FR-043, FR-044 (descarte de respostas tardias) |
| D8 | i18n em dicionário JS com `data-i18n` | Sem dependências; troca instantânea sem nova consulta (FR-016, FR-017) |
| D9 | Tema via `data-theme` + variáveis CSS | Troca imediata sem recarregar (FR-019); paleta em `tokens.css` |
| D10 | `respx` para mock HTTP | Intercepta no transporte do `httpx`, sem alterar código de produção |
| D11 | `requirements.txt` com pin exato de todas as dependências (diretas e transitivas) | Reprodutibilidade (diretriz 7) |
| D12 | Sem `pyproject.toml`/empacotamento | Escopo acadêmico; `src/` no `PYTHONPATH` via `pytest.ini` e `python -m` |

## Fase 0 — Pesquisa (resumo)

Consolidado em [research.md](./research.md). Pontos resolvidos:
- Endpoints e parâmetros de ordenação por recurso do módulo Search.
- Semântica de `incomplete_results`, `total_count` e limite de 1000 resultados.
- Códigos HTTP do GitHub e headers de rate limit (`Retry-After`, `X-RateLimit-Reset`).
- Estratégia de mock HTTP offline com `respx`.
- Estratégia de i18n e tema sem frameworks.
- Versões de dependências e compatibilidade 3.11–3.14.

Nenhum `NEEDS CLARIFICATION` remanescente.

## Fase 1 — Design

Artefatos gerados:
- [data-model.md](./data-model.md) — entidades, campos, validações, enums, mapeamentos de erro e de itens.
- [contracts/library-api.md](./contracts/library-api.md) — API pública do núcleo.
- [contracts/web-api.md](./contracts/web-api.md) — contrato do endpoint `/api/search`.
- [contracts/ui-contract.md](./contracts/ui-contract.md) — estados da UI, i18n, tema, paginação e acessibilidade.
- [quickstart.md](./quickstart.md) — setup do `.venv`, dependências, execução e validação.

### Reavaliação do Constitution Check (pós-design)

| Princípio | Status pós-design | Observação |
|-----------|-------------------|------------|
| I | PASS | `contracts/library-api.md` não expõe nada da web; `web-api.md` só consome a API pública |
| II | PASS | Nenhuma dependência nova além das fixadas; frontend nativo |
| III | PASS | `data-model.md` define a hierarquia completa e o mapeamento HTTP; nenhum segredo em contrato |
| IV | PASS | `quickstart.md` descreve execução offline dos testes e medição de cobertura |
| V | PASS | Todos os artefatos rastreiam FR/EC/SC |

## Complexity Tracking

> Nenhuma violação de constituição. A tabela registra apenas a exceção de verificação automatizada para requisitos exclusivamente visuais.

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| Requisitos exclusivamente visuais (FR-020, FR-021, FR-029, FR-048) verificados por inspeção manual em `quickstart.md` e por revisão em T068, sem teste automatizado | A stack obrigatória (Princípio II) não inclui framework de testes de navegador; adicionar Playwright/Selenium violaria a restrição de dependências | Adicionar um runner de navegador headless aumentaria a superfície de dependências e o tempo de execução offline, contrariando o Princípio IV |
