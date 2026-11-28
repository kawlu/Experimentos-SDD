# GitWrapper

Biblioteca Python para pesquisa na GitHub REST API (módulo Search) e interface web minimalista de consulta.

## Camadas

1. **Núcleo — `src/gitwrapper/`**: cliente síncrono (`httpx`) com oito operações de pesquisa tipadas
   (repositórios, código, commits, issues, pull requests, labels, tópicos e usuários), contratos
   `pydantic` v2, autenticação opcional por `GITHUB_TOKEN`, timeout configurável e hierarquia própria
   de exceções. Não importa nada da camada web.
2. **Web — `src/gitwrapper_web/`**: aplicação Flask que consome **exclusivamente** a API pública do
   núcleo por meio do endpoint JSON interno `/api/search`. Toda a apresentação (tema, i18n,
   paginação de 5 itens, estados) vive em HTML/CSS/JS nativo, sem frameworks frontend.

## Instalação

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Execução

```powershell
python -m gitwrapper_web      # http://127.0.0.1:5000
```

Uso da biblioteca sem a web:

```python
from gitwrapper import GitHubSearchClient, ResourceType, SearchQuery

with GitHubSearchClient() as client:
    result = client.search(SearchQuery(term="httpx", resource=ResourceType.REPOSITORIES, per_page=5))
    print(result.total, result.incomplete)
```

## Testes

```powershell
python -m pytest
```

Todos os testes executam offline (mocks `respx`). Cobertura é exibida no terminal.

## Configuração

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `GITHUB_TOKEN` | — | Token pessoal para consultas autenticadas |
| `GITWRAPPER_TIMEOUT` | `10.0` | Timeout por requisição (segundos) |
| `GITWRAPPER_BASE_URL` | `https://api.github.com` | Base URL da API |
| `GITWRAPPER_USER_AGENT` | `gitwrapper/1.0` | User-Agent enviado |

## Limitações conhecidas

- Navegação limitada a 1000 resultados por consulta (limite da API do GitHub).
- Sem retry automático em rate limit.
- Requisitos exclusivamente visuais são verificados por inspeção manual (ver `specs/001-gitwrapper-search/quickstart.md`).

Documentação completa: [specs/001-gitwrapper-search/quickstart.md](specs/001-gitwrapper-search/quickstart.md).
