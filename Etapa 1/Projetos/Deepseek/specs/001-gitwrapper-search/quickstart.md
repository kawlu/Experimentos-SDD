# Quickstart — GitWrapper

**Feature**: `001-gitwrapper-search` | **Date**: 2026-11-22

Guia de configuração e validação a partir de um ambiente limpo, usando apenas arquivos versionados.

---

## 1. Pré-requisitos

- Python 3.11 ou superior (`python --version`)
- `pip` atualizado (`python -m pip install --upgrade pip`)
- Nenhuma credencial obrigatória: consultas públicas funcionam sem token

---

## 2. Criar e ativar o ambiente virtual

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

> Se o PowerShell bloquear a ativação, execute uma vez:
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

---

## 3. Instalar dependências

```bash
python -m pip install -r requirements.txt
```

Todas as dependências (diretas e transitivas) estão fixadas em `requirements.txt`. A instalação deve concluir sem erros em Python 3.11–3.14.

---

## 4. Configurar variáveis de ambiente (opcional)

Copie o modelo e preencha apenas se precisar de autenticação:

```bash
cp .env.example .env
```

| Variável | Obrigatória | Padrão | Descrição |
|----------|-------------|--------|-----------|
| `GITHUB_TOKEN` | não | — | Token pessoal para consultas autenticadas |
| `GITWRAPPER_TIMEOUT` | não | `10.0` | Timeout por requisição (segundos) |
| `GITWRAPPER_BASE_URL` | não | `https://api.github.com` | Base URL da API |
| `GITWRAPPER_USER_AGENT` | não | `gitwrapper/1.0` | User-Agent enviado |

Carregue no shell (o projeto não lê `.env` automaticamente):

```powershell
$env:GITHUB_TOKEN = "ghp_..."
```

```bash
export GITHUB_TOKEN="ghp_..."
```

---

## 5. Executar a aplicação web

```bash
python -m gitwrapper_web
```

Acesse `http://127.0.0.1:5000`.

Alternativa:

```bash
flask --app gitwrapper_web run
```

---

## 6. Usar a biblioteca sem a web

```bash
python -c "from gitwrapper import GitHubSearchClient, ResourceType, SearchQuery; c = GitHubSearchClient(); r = c.search(SearchQuery(term='httpx', resource=ResourceType.REPOSITORIES, per_page=5)); print(r.total, r.incomplete, len(r.items))"
```

Nenhum servidor web é iniciado (SC-010).

---

## 7. Executar os testes

```bash
python -m pytest
```

- Todos os testes devem passar **sem acesso à rede** (mocks `respx`).
- Cobertura é exibida no terminal (`--cov=src --cov-report=term-missing`).
- Relatório HTML opcional:

```bash
python -m pytest --cov=src --cov-report=html
```

Abrir `htmlcov/index.html`.

---

## 8. Cenários de validação manual

| # | Cenário | Resultado esperado | Requisito |
|---|---------|--------------------|-----------|
| V1 | Abrir a página | Tema escuro, textos em pt-BR, contêiner oculto | FR-013, FR-015, FR-045 |
| V2 | Pesquisar `httpx` sem escolher tipo | Resultados de repositórios, total exibido, até 5 itens | US1, FR-024, FR-031 |
| V3 | Pesquisar termo inexistente (`zzzzqqqxxx`) | Mensagem de estado vazio, sem erro | EC-05, FR-034 |
| V4 | Pesquisar termo com muitos resultados e avançar páginas | "Página X de Y", `prev` desabilitado na 1ª, `next` na última | FR-035, FR-037 |
| V5 | Alternar idioma com resultados visíveis | Todos os textos mudam; resultados e página preservados | FR-016, FR-017 |
| V6 | Alternar tema | Cores mudam imediatamente; ícone sol/lua alterna | FR-019, FR-020 |
| V7 | Clicar no ✕ vermelho | Contêiner oculto; termo e categoria preservados | FR-030 |
| V8 | Submeter termo vazio | Mensagem de validação; nenhuma requisição | FR-027, EC-01 |
| V9 | Limpar durante consulta em andamento | Resultados não reaparecem | EC-17, FR-043 |
| V10 | Navegar apenas com teclado | Todos os controles acessíveis e focáveis | FR-048, SC-011 |
| V11 | Alternar tema e observar o ícone | Sol no tema escuro, lua no tema claro | FR-020 |
| V12 | Redimensionar a janela até 320 px | Layout sem rolagem horizontal; controles de idioma/tema com mesma altura e alinhamento | FR-021, FR-048 |
| V13 | Navegar entre páginas consecutivas com conjunto estável | Nenhum item repetido entre páginas | FR-039 |
| V14 | Simular credenciais inválidas (`GITHUB_TOKEN` inválido) | Mensagem de credenciais inválidas, distinta de autenticação necessária | EC-09, FR-008 |
| V15 | Simular timeout (`GITWRAPPER_TIMEOUT=0.001`) | Mensagem de timeout, distinta de falha de comunicação | EC-11, FR-011b |
| V16 | Pesquisar termo com mais de 256 caracteres | Mensagem de validação; nenhuma requisição | FR-002, SC-003 |

---

## 9. Verificação de separação de camadas

```bash
python -m pytest tests/unit/core/test_architecture.py
```

Garante que `gitwrapper` não importa `gitwrapper_web` nem `flask` (Princípio I).

---

## 10. Estrutura de referência

- Contratos: [contracts/library-api.md](./contracts/library-api.md), [contracts/web-api.md](./contracts/web-api.md), [contracts/ui-contract.md](./contracts/ui-contract.md)
- Modelos e validações: [data-model.md](./data-model.md)
- Decisões técnicas: [research.md](./research.md)
