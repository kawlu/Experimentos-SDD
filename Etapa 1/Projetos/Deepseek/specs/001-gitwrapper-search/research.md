# Research — GitWrapper (Fase 0)

**Feature**: `001-gitwrapper-search` | **Date**: 2026-11-22

Este documento resolve as incógnitas técnicas do plano. Cada decisão registra o que foi escolhido, por quê e quais alternativas foram descartadas.

---

## R1. Endpoints e parâmetros do módulo Search

**Decision**: usar `GET https://api.github.com/search/{resource}` com `q` obrigatório e os parâmetros `page`, `per_page`, `sort`, `order` conforme a tabela abaixo.

| Recurso | Endpoint | `sort` permitido | `order` |
|---------|----------|------------------|---------|
| Repositórios | `/search/repositories` | `stars`, `forks`, `help-wanted-issues`, `updated` | `asc`/`desc` |
| Código | `/search/code` | `indexed` (apenas) | `asc`/`desc` |
| Commits | `/search/commits` | `author-date`, `committer-date` | `asc`/`desc` |
| Issues | `/search/issues` | `comments`, `reactions`, `reactions-+1`, `reactions--1`, `reactions-smile`, `reactions-thinking_face`, `reactions-heart`, `reactions-tada`, `interactions`, `created`, `updated` | `asc`/`desc` |
| Pull requests | `/search/issues` com `q` acrescido de `is:pr` | mesmos de issues | `asc`/`desc` |
| Labels | `/search/labels` | `created`, `updated` | `asc`/`desc` |
| Tópicos | `/search/topics` | `created`, `updated` | `asc`/`desc` |
| Usuários | `/search/users` | `followers`, `repositories`, `joined` | `asc`/`desc` |

**Rationale**: a tabela é a fonte única de verdade para `resource_specs.py`; validação de `sort` por recurso atende EC-03 e FR-003 sem duplicação.

**Alternatives considered**:
- *Aceitar qualquer `sort` e deixar o GitHub rejeitar*: descartado — violaria EC-03 (erro de validação local específico) e geraria chamadas inúteis.
- *Um único endpoint genérico com `type`*: descartado — a API não oferece essa forma.

**Nota**: pull requests são pesquisados no endpoint de issues com o qualificador `is:pr`; o parser distingue PR de issue pelo campo `pull_request` presente no item.

---

## R2. Semântica de `total_count`, `incomplete_results` e limite de 1000

**Decision**:
- `total_count` é exposto cru em `SearchResult.total`.
- `incomplete_results` é exposto como `SearchResult.incomplete: bool` (FR-005, FR-007).
- O núcleo **não** trunca `total`; a regra de apresentação `min(total, 1000)` fica na camada web (FR-035a, EC-06).
- O núcleo valida `page * per_page <= 1000` e rejeita páginas além do limite acessível com `ValidationError` (EC-06, FR-038), evitando requisições que o GitHub recusaria.

**Rationale**: mantém o núcleo fiel à API e concentra a regra de exibição na apresentação, sem duplicar lógica (Princípio I).

**Alternatives considered**:
- *Truncar `total` no núcleo*: descartado — perderia informação para consumidores programáticos (SC-002).
- *Não validar o limite no núcleo*: descartado — geraria erro HTTP 422 opaco em vez de erro de validação claro.

---

## R3. Mapeamento de falhas HTTP → exceções semânticas

**Decision**: mapeamento determinístico em `http/error_mapper.py`:

| Condição observada | Exceção |
|--------------------|---------|
| `q` vazio/só espaços, `page < 1`, `per_page` fora de 1–100, `sort` incompatível, página além de 1000 | `ValidationError` (antes de qualquer HTTP) |
| HTTP 422 com mensagem de sintaxe de busca | `SearchSyntaxError` |
| HTTP 401 | `AuthenticationError` |
| HTTP 403 com `X-RateLimit-Remaining: 0` ou HTTP 429 | `RateLimitError` (com `retry_after`/`reset_at` quando informados) |
| HTTP 403 sem rate limit esgotado | `PermissionDeniedError` |
| HTTP 404 | `ResourceNotFoundError` |
| HTTP 5xx | `ServiceUnavailableError` |
| `httpx.TimeoutException` | `TimeoutError` |
| `httpx.TransportError`/`ConnectError` | `CommunicationError` |
| JSON inválido ou campos obrigatórios ausentes | `InvalidResponseError` |

**Rationale**: atende FR-008, EC-04, EC-09, EC-10, EC-11, EC-12 e garante que nenhuma exceção de `httpx` vaze (Princípio III).

**Alternatives considered**:
- *Uma única exceção com `code` string*: descartado — consumidores perderiam a possibilidade de `except` específico.
- *Retry automático em 403/429*: descartado por FR-011a.

---

## R4. Autenticação e configuração

**Decision**: `Settings` (pydantic `BaseSettings`-like, implementado com `os.environ` + `pydantic` para evitar dependência extra) lê:
- `GITHUB_TOKEN` (opcional) → header `Authorization: Bearer <token>`
- `GITWRAPPER_TIMEOUT` (opcional, padrão `10.0`)
- `GITWRAPPER_BASE_URL` (opcional, padrão `https://api.github.com`, útil para testes)
- `GITWRAPPER_USER_AGENT` (opcional, padrão `gitwrapper/1.0`)

O token também pode ser injetado explicitamente no construtor do cliente (para scripts), mas **nunca** é aceito pela camada web.

**Rationale**: FR-009, FR-010, FR-011b, Princípio III. Evita `pydantic-settings` como dependência adicional.

**Alternatives considered**:
- *`pydantic-settings`*: descartado — dependência extra sem ganho relevante para 4 variáveis.
- *`python-dotenv`*: descartado — o `.env` é carregado pelo shell/usuário; o projeto documenta `set`/`export` no quickstart.

---

## R5. Mock HTTP offline

**Decision**: `respx` intercepta o transporte do `httpx` (`respx.mock` / `respx.MockRouter`), permitindo simular status, headers (`Retry-After`, `X-RateLimit-*`), corpos JSON e exceções de transporte (`httpx.ConnectError`, `httpx.ReadTimeout`).

**Rationale**: atende Princípio IV (testes sem rede) sem alterar código de produção nem injetar transporte falso manualmente.

**Alternatives considered**:
- *`httpx.MockTransport` puro*: viável, mas mais verboso para roteamento por URL/query; `respx` reduz boilerplate.
- *`responses`/`requests-mock`*: descartado — exigiria `requests`, contrariando a stack obrigatória.

---

## R6. Estratégia de i18n sem frameworks

**Decision**: dicionário JS (`i18n.js`) com chaves estáveis; elementos marcados com `data-i18n`, `data-i18n-placeholder`, `data-i18n-aria-label`. A troca de idioma percorre o DOM e substitui textos; mensagens dinâmicas (erros, estados) usam `t(key, params)`.

**Rationale**: FR-016, FR-017, FR-041, SC-009 — troca instantânea, sem nova consulta e sem dependências.

**Alternatives considered**:
- *Flask-Babel*: descartado — exigiria recarregar a página ou nova requisição, violando FR-017.
- *Arquivos JSON carregados via `fetch`*: viável, mas adiciona latência e estado de carregamento; dicionários embutidos são suficientes para 2 idiomas.

---

## R7. Tema e paleta

**Decision**: `data-theme="dark|light"` no `<html>`; variáveis CSS em `tokens.css`. Tema escuro (padrão, FR-045): navbar `#010409`, fundo `#0D1117`, superfícies `#151B23`, texto `#F0F6FC`, texto secundário `#9198A1`, destaque `#238636`, neutro `#212830`. Tema claro (FR-046): navbar `#F6F8FA`, fundo `#FFFFFF`, superfícies `#F6F8FA`, texto `#1F2328`, texto secundário `#59636E`, destaque `#1F883D`, neutro `#EAEEF2`, borda `#D1D9E0`.

**Rationale**: FR-019, FR-020, FR-045, FR-046, FR-047; contraste AA verificado para texto principal/secundário nos dois temas.

**Alternatives considered**:
- *`prefers-color-scheme` como padrão*: descartado — FR-045 exige escuro como padrão inicial.
- *Classes utilitárias por componente*: descartado — variáveis CSS permitem troca atômica.

---

## R8. Paginação de 5 itens e descarte de respostas tardias

**Decision**:
- A web solicita `per_page=5` ao núcleo e calcula `total_pages = 0` quando `total == 0`, senão `ceil(min(total, 1000) / 5)` (FR-035a).
- Cada requisição recebe um `requestId` incremental; ao concluir, o resultado só é aplicado se `requestId === currentRequestId` e o contêiner não foi limpo (FR-043, FR-044, EC-16, EC-17).
- `AbortController` cancela a requisição anterior quando uma nova é disparada.

**Rationale**: atende SC-012 e EC-16/EC-17 de forma simples e determinística.

**Alternatives considered**:
- *Debounce apenas*: insuficiente — não impede resposta tardia de sobrescrever estado.
- *Fila de requisições*: complexidade desnecessária para uma única consulta por vez.

---

## R9. Versões de dependências e compatibilidade

**Decision**: `requirements.txt` com pin exato:

```text
# Runtime — núcleo
httpx==0.28.1
pydantic==2.14.4
pydantic-core==2.50.5
annotated-types==0.8.0
typing-extensions==4.16.0
typing-inspection==0.4.5
anyio==4.16.0
certifi==2026.11.20
httpcore==1.0.9
h11==0.16.0
idna==3.20

# Runtime — web
flask==3.1.3
blinker==1.9.0
click==8.5.1
itsdangerous==2.2.0
jinja2==3.1.6
markupsafe==3.0.4
werkzeug==3.1.9

# Testes
pytest==9.2.0
pytest-cov==7.1.0
coverage==7.17.4
pluggy==1.7.0
iniconfig==2.3.1
packaging==26.3
pygments==2.21.0
colorama==0.4.6
respx==0.23.1
```

**Rationale**: diretriz 7 (reprodutibilidade). Todas as versões foram verificadas no PyPI com `requires_python` compatível com 3.11 e wheels `cp311`/`cp314` `win_amd64` disponíveis para os pacotes binários (`pydantic-core`, `coverage`, `markupsafe`).

**Limitação registrada**: a consulta ao PyPI para as dependências extras do pacote `coverage` foi interrompida por solicitação do usuário. O pacote `coverage` não declara dependências obrigatórias conhecidas além de extras opcionais (`toml`); a instalação será validada no quickstart com `pip install -r requirements.txt` em ambiente limpo. Caso o `pip` reporte dependência transitiva ausente, ela deve ser adicionada com pin exato.

**Alternatives considered**:
- *Faixas (`>=`) em vez de pins*: descartado — contraria a diretriz 7.
- *`requirements-dev.txt` separado*: descartado — a diretriz 7 pede um único `requirements.txt` cobrindo biblioteca, web e testes.

---

## R10. Estrutura de testes e cobertura

**Decision**:
- `tests/unit/core/` — validação, specs, mapeamento de erro, parsing, cliente, limites, auth/config, arquitetura.
- `tests/unit/web/` — rotas, serializadores, códigos de erro.
- `tests/contract/` — forma estável de `SearchResult` e do JSON de `/api/search`.
- `pytest.ini` define `pythonpath = src`, `testpaths = tests`, `addopts = --cov=src --cov-report=term-missing`.
- Fixtures JSON em `tests/fixtures/github/` por recurso.

**Rationale**: Princípio IV e diretriz 5; cobertura mensurável com `pytest-cov`.

**Alternatives considered**:
- *Testes de UI com Selenium/Playwright*: descartado — adicionaria dependência e navegador; os comportamentos essenciais de UI são verificados por testes de contrato do JSON e por revisão manual documentada no quickstart.

---

## R11. Execução da aplicação

**Decision**: `python -m gitwrapper_web` (com `__main__.py`) inicia o servidor de desenvolvimento Flask em `127.0.0.1:5000`. A factory `create_app()` permite testes com `test_client()`.

**Rationale**: simplicidade, sem `flask run` dependente de variáveis de ambiente adicionais.

**Alternatives considered**:
- *`flask --app gitwrapper_web run`*: viável, mas exige `FLASK_APP`; documentado como alternativa no quickstart.
