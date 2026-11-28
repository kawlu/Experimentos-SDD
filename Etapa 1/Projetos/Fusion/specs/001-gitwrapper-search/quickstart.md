# Quickstart

## Prerequisites

- Python 3.11 ou superior
- GitHub REST API acessível
- Token opcional em `GITHUB_TOKEN`; não é necessário para pesquisas públicas permitidas

## Create and activate the environment

From the repository root:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

On activation failure due to PowerShell execution policy, use an equivalent supported environment activation command for the terminal.

## Configure the environment

Copy `.env.example` to `.env` and configure optional values:

```text
GITHUB_TOKEN=
FLASK_HOST=127.0.0.1
FLASK_PORT=5000
FLASK_DEBUG=false
```

No token real deve ser versionado. `.env`, `.venv/`, caches, relatórios e artefatos temporários devem permanecer no `.gitignore`.

## Run the application

After implementation:

```powershell
python -m web.app
```

Open `http://127.0.0.1:5000`.

## Use the core directly

```powershell
python -c "from gitwrapper import GitWrapperClient; r=GitWrapperClient().search(term='python', category='repositories', page=1, per_page=5); print(r.total_count, r.incomplete_results)"
```

## Run tests

```powershell
pytest
pytest --cov=gitwrapper --cov=web --cov-report=term-missing
```

The test suite must run without real GitHub calls. Network, status, timeout and malformed response scenarios use mocks.

## Validation scenarios

1. Execute a repository search without `GITHUB_TOKEN` and confirm total, incompleteness and mapped items.
2. Search with an empty or whitespace-only term and confirm local validation before any HTTP call.
3. Repeat the valid search for each category and confirm the category-specific item fields.
4. Request `page=1`, `per_page=5` and advance until the minimum of `total_count` and the effective `service_navigation_limit`; confirm unavailable navigation controls.
5. Run mocked 401, 403, 422, 429, timeout, communication, 503 and malformed response cases; confirm distinct semantics and no sensitive payload.
6. In the browser, change language and theme without changing the search criteria or reloading.
7. Start a search, activate Clear, and confirm that a late response does not restore the container.
8. Submit two searches consecutively and confirm that only the newest request may update results.
9. With less than, exactly 5, and more than 5 items, confirm no more than 5 items are displayed per page.
10. In automated browser checks, verify language/theme updates complete in under 1 second and keyboard navigation works at 320x640, 768x1024, and 1440x900 without focus loss or overlap.

## References

- Public library contract: [contracts/library-public.md](./contracts/library-public.md)
- Web contract: [contracts/web-api.md](./contracts/web-api.md)
- Data model: [data-model.md](./data-model.md)
