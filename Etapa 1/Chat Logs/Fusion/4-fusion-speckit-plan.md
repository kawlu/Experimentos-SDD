User: /speckit-plan

Elabore o plano técnico de implementação do projeto GitWrapper, utilizando a constituição e a especificação funcional consolidada após a etapa de clarificação.

Adote as seguintes diretrizes técnicas:

### 1. Arquitetura

- Organize o projeto em duas camadas independentes: biblioteca Python (núcleo) e aplicação web (apresentação).
- A biblioteca deve funcionar autonomamente, sem depender do servidor web.
- A aplicação web deve consumir exclusivamente as interfaces públicas da biblioteca para realizar pesquisas.
- Mantenha separadas as responsabilidades de comunicação HTTP, validação de dados, tratamento de erros e apresentação.

### 2. Tecnologias

- Python 3.11 ou superior.
- `httpx` para comunicação com a GitHub REST API.
- `pydantic` v2 para modelos e validação de dados.
- `pytest` para testes automatizados.
- `pytest-cov` para mensuração da cobertura de testes.
- Servidor web Python leve, com preferência por Flask.
- HTML, CSS e JavaScript nativo para a interface, sem frameworks frontend complexos ou ferramentas de build Node.js.

### 3. Biblioteca GitWrapper

- Planeje operações de busca para todos os recursos previstos na especificação.
- Utilize contratos de entrada e saída consistentes, com tipagem explícita.
- Centralize o tratamento de erros em uma hierarquia de exceções próprias do GitWrapper.
- Considere paginação, ordenação, autenticação opcional e limites da API.
- Mantenha as credenciais exclusivamente em variáveis de ambiente.
- Garanta que o núcleo possa ser importado e utilizado sem inicializar a aplicação web.

### 4. Interface web

- Planeje uma interface responsiva, minimalista e inspirada no GitHub.
- Preserve as cores e os requisitos visuais definidos na especificação.
- Inclua alternância de tema com ícones de sol e lua.
- Inclua internacionalização para `pt-BR` e `en-US`.
- Utilize um contêiner de resultados com cabeçalho, botão de limpeza, linha divisória e paginação de cinco resultados por página.
- Evite duplicar regras de negócio da biblioteca na camada web.

### 5. Testes e validação

- Planeje testes unitários para as funcionalidades públicas da biblioteca.
- Utilize mocks de HTTP para evitar dependência de chamadas reais ao GitHub durante os testes automatizados.
- Inclua testes para entradas inválidas, paginação, erros da API, rate limits e autenticação.
- Planeje testes dos comportamentos essenciais da interface web, incluindo pesquisa, alternância de tema, idioma e limpeza dos resultados.
- Organize os testes de maneira que a cobertura possa ser medida com `pytest-cov`.

### 6. Restrições

- Não implemente funcionalidades nesta etapa.
- Não altere requisitos funcionais já aprovados.
- Não acrescente recursos fora do escopo.
- Priorize simplicidade, separação de responsabilidades, testabilidade e facilidade de manutenção.
- Documente decisões arquiteturais relevantes e suas justificativas, especialmente quando houver alternativas técnicas viáveis.

### 7. Ambiente virtual e gerenciamento de dependências

- Utilize um ambiente virtual Python (`.venv`) na raiz do projeto, criado por meio do módulo nativo `venv`.
- Inclua um arquivo `requirements.txt` na raiz do projeto, contendo as dependências necessárias para executar a biblioteca, a aplicação web e os testes automatizados.
- Defina versões explícitas das dependências para favorecer a reprodutibilidade do ambiente.
- Inclua `.venv/`, arquivos de cache, artefatos temporários e arquivos `.env` no `.gitignore`.
- Disponibilize um arquivo `.env.example` com as variáveis de ambiente necessárias, sem credenciais reais.
- Documente no `quickstart.md` os procedimentos para criar e ativar o ambiente virtual, instalar as dependências e executar a aplicação e os testes.
- Considere a compatibilidade com Python 3.11 ou superior.
- Garanta que o projeto possa ser configurado a partir de um ambiente limpo, utilizando apenas os arquivos versionados e as instruções documentadas.

Copilot: Read skill [speckit-plan]()
Completed with input: {"skill":"speckit-plan"}

Read skill [speckit-plan]()
Completed with input: {"skill":"speckit-plan"}

Vou preparar o plano a partir da especificação consolidada e da constituição do projeto.

Requested chat rename
Completed with input: {
  "title": "Planejar implementação do GitWrapper",
  "automatic": true
}

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\specs\\001-gitwrapper-search\\spec.md"
}

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\.specify\\memory\\constitution.md"
}

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\.specify\\templates\\plan-template.md"
}

Find files matching `.specify/extensions.yml`

Find files matching `**/{pyproject.toml,requirements.txt,.gitignore,.env.example}`

Find files matching `.specify/scripts/powershell/*`

Ran terminal command: & ".specify/scripts/powershell/setup-plan.ps1" -Json

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\specs\\001-gitwrapper-search\\plan.md"
}

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\specs\\001-gitwrapper-search\\checklists\\requirements.md"
}

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\.gitignore"
}
Tool execution failed: Path does not exist

Find files matching `specs/001-gitwrapper-search/**/*`

A especificação já está completa e sem ambiguidades; agora vou consolidar decisões técnicas e contratos antes da geração das tarefas.

Edit []()
Completed with input: "*** Begin Patch\n*** Update File: C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\specs\\001-gitwrapper-search\\plan.md\n@@\n-# Implementation Plan: [FEATURE]\n-\n-**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]\n-\n-**Input**: Feature specification from `/specs/[###-feature-name]/spec.md`\n-\n-**Note**: This template is filled in by the `/speckit-plan` command; its definition describes the execution workflow.\n+# Implementation Plan: GitWrapper Search\n+\n+**Branch**: `001-gitwrapper-search` | **Date**: 2026-11-22 | **Spec**: [spec.md](./spec.md)\n+\n+**Input**: Feature specification from `/specs/001-gitwrapper-search/spec.md`\n@@\n ## Summary\n \n-[Extract from feature spec: primary requirement + technical approach from research]\n+Implementar o GitWrapper como duas camadas separadas: uma biblioteca Python independente para validação, comunicação HTTP e mapeamento da GitHub REST API; e uma aplicação Flask mínima que expõe a biblioteca por rotas web e interface responsiva em HTML, CSS e JavaScript nativo.\n+\n+O núcleo receberá consultas tipadas com Pydantic v2, aplicará validação de domínio e converterá respostas e falhas HTTP em uma hierarquia própria de exceções. A interface consumirá exclusivamente os contratos públicos do núcleo, manterá idioma e tema em sessão da página e gerenciará a apresentação de 5 resultados por página sem duplicar regras de negócio.\n@@\n-**Language/Version**: [e.g., Python 3.11, Swift 5.9, Rust 1.75 or NEEDS CLARIFICATION]\n-\n-**Primary Dependencies**: [e.g., FastAPI, UIKit, LLVM or NEEDS CLARIFICATION]\n-\n-**Storage**: [if applicable, e.g., PostgreSQL, CoreData, files or N/A]\n-\n-**Testing**: [e.g., pytest, XCTest, cargo test or NEEDS CLARIFICATION]\n-\n-**Target Platform**: [e.g., Linux server, iOS 15+, WASM or NEEDS CLARIFICATION]\n-\n-**Project Type**: [e.g., library/cli/web-service/mobile-app/compiler/desktop-app or NEEDS CLARIFICATION]\n-\n-**Performance Goals**: [domain-specific, e.g., 1000 req/s, 10k lines/sec, 60 fps or NEEDS CLARIFICATION]\n-\n-**Constraints**: [domain-specific, e.g., <200ms p90, <100MB memory, offline-capable or NEEDS CLARIFICATION]\n-\n-**Scale/Scope**: [domain-specific, e.g., 10k users, 1M LOC, 500 screens or NEEDS CLARIFICATION]\n+**Language/Version**: Python 3.11+\n+\n+**Primary Dependencies**: httpx, Pydantic v2, Flask, pytest, pytest-cov\n+\n+**Storage**: Não aplicável; a sessão da interface será mantida no navegador. Nenhum banco ou cache persistente será introduzido.\n+\n+**Testing**: pytest com `httpx.MockTransport` ou mock equivalente para testes de rede; pytest-cov para cobertura.\n+\n+**Target Platform**: Biblioteca multiplataforma Python; aplicação web executada localmente em servidor Flask.\n+\n+**Project Type**: Biblioteca Python + aplicação web de apresentação.\n+\n+**Performance Goals**: respostas simples sujeitas ao tempo da API externa; uma pesquisa por requisição web, sem retries automáticos e sem bloqueios ou chamadas diretas entre navegação e GitHub.\n+\n+**Constraints**: máximo efetivo de navegação da API; quantidade núcleo entre 1 e 100; apresentação web limitada a 5 itens; token somente em `GITHUB_TOKEN`; sem tradução dos dados externos; sem frameworks frontend ou Node.js.\n+\n+**Scale/Scope**: consulta individual, 7 categorias de pesquisa, sessões de navegador independentes e testes unitários/controlados.\n@@\n- [Gates determined based on constitution file]\n+### Gate pre-design\n+\n+| Gate | Avaliação | Resultado |\n+|---|---|---|\n+| Independência do núcleo | Design separará `gitwrapper/` de `web/`; pacotes web não poderão ser importados pelo núcleo | PASS |\n+| Stack obrigatória | Python 3.11+, httpx, Pydantic v2, Flask e pytest conforme especificação | PASS |\n+| Segurança de credenciais | Token somente em variável de ambiente; nunca em formulário ou contrato web | PASS |\n+| Tratamento semântico de erros | Hierarquia própria no núcleo; HTTP exceptions serão traduzidas | PASS |\n+| Testabilidade | HTTP mockado, contratos públicos independentes e cobertura pytest-cov | PASS |\n+| Escopo e rastreabilidade | Cada plano e contrato será vinculado às FR/SC relevantes | PASS |\n+\n+Nenhum gate da constituição exige exceção.\n@@\n-### Documentation (this feature)\n+### Documentation (this feature)\n@@\n-### Source Code (repository root)\n-<!--\n-  ACTION REQUIRED: Replace the placeholder tree below with the concrete layout\n-  for this feature. Delete unused options and expand the delivered plan must\n-  not introduce unsupported directories.\n--->\n-\n-```text\n-# [REMOVE IF UNUSED] Option 1: Single project (DEFAULT)\n-src/\n-├── models/\n-├── services/\n-├── cli/\n-└── lib/\n-\n-tests/\n-├── contract/\n-├── integration/\n-└── unit/\n-\n-# [REMOVE IF UNUSED] Option 2: Web application (when \"frontend\" + \"backend\" detected)\n-backend/\n-├── src/\n-│   ├── models/\n-│   ├── services/\n-│   └── api/\n-└── tests/\n-\n-frontend/\n-├── src/\n-│   ├── components/\n-│   ├── pages/\n-│   └── services/\n-└── tests/\n-\n-# [REMOVE IF UNUSED] Option 3: Mobile + API (when \"iOS/Android\" detected)\n-api/\n-├── src/\n-├── models/\n-└── tests/\n-```\n-\n-**Structure Decision**: [Document the selected structure and reference the real\n-directories captured above]\n+### Source Code (repository root)\n+\n+```text\n+gitwrapper/\n+├── __init__.py\n+├── client.py\n+├── exceptions.py\n+├── models/\n+│   ├── query.py\n+│   ├── responses.py\n+│   └── items.py\n+├── services/\n+│   ├── search.py\n+│   └── mappers.py\n+└── transport/\n+    └── http.py\n+\n+web/\n+├── app.py\n+├── routes.py\n+├── templates/\n+│   └── index.html\n+├── static/\n+│   ├── css/\n+│   └── js/\n+└── i18n/\n+    ├── pt-BR.json\n+    └── en-US.json\n+\n+tests/\n+├── unit/\n+│   ├── test_models.py\n+│   ├── test_search.py\n+│   ├── test_transport.py\n+│   └── test_exceptions.py\n+└── web/\n+    ├── test_routes.py\n+    └── test_browser_contract.py\n+\n+requirements.txt\n+.env.example\n+.gitignore\n+specs/001-gitwrapper-search/\n+├── plan.md\n+├── research.md\n+├── data-model.md\n+├── quickstart.md\n+└── contracts/\n+```\n+\n+**Structure Decision**: usar um pacote `gitwrapper/` como núcleo reutilizável e um pacote `web/` dependente dele. A aplicação Flask chama somente `GitWrapperClient` e seus modelos públicos; o núcleo não importa Flask, templates ou módulos da apresentação.\n*** End Patch\n"
Tool execution failed: Failed to apply patch: Error: Failed to find expected lines in C:\Users\lucas\Área de Trabalho\Programação\Faculdade\Github-api-spec - 2\specs\001-gitwrapper-search\plan.md:
**Language/Version**: [e.g., Python 3.11, Swift 5.9, Rust 1.75 or NEEDS CLARIFICATION]

**Primary Dependencies**: [e.g., FastAPI, UIKit, LLVM or NEEDS CLARIFICATION]

**Storage**: [if applicable, e.g., PostgreSQL, CoreData, files or N/A]

**Testing**: [e.g., pytest, XCTest, cargo test or NEEDS CLARIFICATION]

**Target Platform**: [e.g., Linux server, iOS 15+, WASM or NEEDS CLARIFICATION]

**Project Type**: [e.g., library/cli/web-service/mobile-app/compiler/desktop-app or NEEDS CLARIFICATION]

**Performance Goals**: [domain-specific, e.g., 1000 req/s, 10k lines/sec, 60 fps or NEEDS CLARIFICATION]

**Constraints**: [domain-specific, e.g., <200ms p90, <100MB memory, offline-capable or NEEDS CLARIFICATION]

**Scale/Scope**: [domain-specific, e.g., 10k users, 1M LOC, 500 screens or NEEDS CLARIFICATION]

Edit []()

Edit [](), [](), [](), [](), []()

Edit [](), []()

O planejamento foi concluído; falta apenas verificar os artefatos gerados e confirmar que não há hooks posteriores registrados.

Find files matching `specs/001-gitwrapper-search/**/*`

Find files matching `.specify/extensions.yml`

Read [](), line 1 to the end
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\specs\\001-gitwrapper-search\\plan.md",
  "view_range": [
    1,
    -1
  ]
}

Plano técnico concluído para o GitWrapper.

**Branch:** `001-gitwrapper-search`  
**Plano:** [plan.md](</Users/lucas/Área de Trabalho/Programação/Faculdade/Github-api-spec - 2/specs/001-gitwrapper-search/plan.md>)>

### Artefatos gerados

- [research.md](</Users/lucas/Área de Trabalho/Programação/Faculdade/Github-api-spec - 2/specs/001-gitwrapper-search/research.md>)
- [data-model.md](</Users/lucas/Área de Trabalho/Programação/Faculdade/Github-api-spec - 2/specs/001-gitwrapper-search/data-model.md>)
- [library-public.md](</Users/lucas/Área de Trabalho/Programação/Faculdade/Github-api-spec - 2/specs/001-gitwrapper-search/contracts/library-public.md>)
- [web-api.md](</Users/lucas/Área de Trabalho/Programação/Faculdade/Github-api-spec - 2/specs/001-gitwrapper-search/contracts/web-api.md>)
- [quickstart.md](</Users/lucas/Área de Trabalho/Programação/Faculdade/Github-api-spec - 2/specs/001-gitwrapper-search/quickstart.md>)

Nenhum hook de extensão foi encontrado. Nenhuma implementação ou alteração funcional foi realizada nesta etapa.