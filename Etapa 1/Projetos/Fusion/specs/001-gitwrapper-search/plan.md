# Implementation Plan: GitWrapper Search

**Branch**: `001-gitwrapper-search`
**Date**: 2026-11-22
**Spec**: [spec.md](./spec.md)

## Summary

Implementar o GitWrapper como duas camadas separadas: uma biblioteca Python independente para validação, comunicação HTTP e mapeamento da GitHub REST API; e uma aplicação Flask mínima que expõe a biblioteca por rotas web e interface responsiva em HTML, CSS e JavaScript nativo.

O núcleo receberá consultas tipadas com Pydantic v2, aplicará validação de domínio e converterá respostas e falhas HTTP em uma hierarquia própria de exceções. A interface consumirá exclusivamente os contratos públicos do núcleo, manterá idioma e tema na sessão da página e gerenciará a apresentação de 5 resultados por página sem duplicar regras de negócio.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**: httpx, Pydantic v2, Flask, pytest, pytest-cov

**Storage**: Não aplicável. A sessão da interface será mantida no navegador; nenhum banco ou cache persistente será introduzido.

**Testing**: pytest com transporte HTTP mockado para evitar chamadas reais ao GitHub; pytest-cov para cobertura.

**Target Platform**: Biblioteca multiplataforma Python; aplicação web executada localmente em servidor Flask.

**Project Type**: Biblioteca Python mais aplicação web de apresentação.

**Performance Goals**: uma consulta externa por ação do usuário, sem retry automático; alternâncias de idioma e tema devem atualizar a apresentação em menos de 1 segundo nos testes automatizados. A latência da API GitHub depende do serviço externo e não há metas de throughput da aplicação.

**Constraints**: máximo efetivo de navegação informado pela API para cada consulta; quantidade do núcleo entre 1 e 100; apresentação web limitada a 5 itens; token somente em `GITHUB_TOKEN`; sem tradução dos dados externos; sem frameworks frontend ou Node.js.

**Scale/Scope**: consulta individual, 7 categorias de pesquisa, sessões de navegador independentes e testes unitários/controlados.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Gate | Avaliação | Resultado |
|---|---|---|
| Independência do núcleo | Separar `gitwrapper/` de `web/`; o núcleo não poderá importar Flask ou apresentação | PASS |
| Stack obrigatória | Python 3.11+, httpx, Pydantic v2, Flask e pytest conforme especificação | PASS |
| Segurança de credenciais | Token somente em `GITHUB_TOKEN`; nunca em formulário ou contrato web | PASS |
| Tratamento semântico de erros | Hierarquia própria no núcleo; exceções HTTP serão traduzidas | PASS |
| Testabilidade | HTTP mockado, contratos públicos independentes e cobertura pytest-cov | PASS |
| Escopo e rastreabilidade | Cada plano e contrato será vinculado às FR/SC relevantes | PASS |

Nenhum gate da constituição exige exceção.

### Post-Phase 1 re-check

| Gate | Resultado pós-design |
|---|---|
| Independência do núcleo | PASS: os contratos públicos e o modelo isolam `gitwrapper/` da aplicação Flask |
| Stack obrigatória | PASS: decisões registradas em research usam somente tecnologias permitidas |
| Segurança de credenciais | PASS: `GITHUB_TOKEN` é a única origem de token, ausente do contrato web |
| Tratamento semântico de erros | PASS: hierarquia própria e contrato web sem payload sensível |
| Testabilidade | PASS: transporte mockado, testes unitários e web e pytest-cov planejados |
| Escopo e rastreabilidade | PASS: FR/SC são cobertos por cenários e decisões documentadas |

## Project Structure

### Documentation (this feature)

```text
specs/001-gitwrapper-search/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
└── tasks.md
```

### Source Code (repository root)

```text
gitwrapper/
├── __init__.py
├── client.py
├── exceptions.py
├── models/
│   ├── query.py
│   ├── responses.py
│   └── items.py
├── services/
│   ├── search.py
│   └── mappers.py
└── transport/
    └── http.py

web/
├── app.py
├── routes.py
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── styles.css
│   └── js/
│       └── app.js
└── i18n/
    ├── pt-BR.json
    └── en-US.json

tests/
├── unit/
│   ├── test_models.py
│   ├── test_search.py
│   ├── test_transport.py
│   └── test_exceptions.py
└── web/
    ├── test_routes.py
    └── test_browser_contract.py

requirements.txt
.env.example
.gitignore
```

**Structure Decision**: usar um pacote `gitwrapper/` como núcleo reutilizável e um pacote `web/` dependente dele. A aplicação Flask chama somente `GitWrapperClient` e seus modelos públicos; o núcleo não importa Flask, templates ou módulos da apresentação.

## Implementation Strategy

1. Estabelecer modelos Pydantic de consulta e resultado, enums de categoria, validação de página e quantidade e hierarquia de exceções.
2. Implementar transporte httpx configurável, cabeçalhos da API GitHub, leitura opcional de `GITHUB_TOKEN`, tradução de status HTTP e ausência de retry.
3. Implementar operações públicas para cada categoria, adaptadores específicos que preservam campos obrigatórios e toleram opcionais nulos, e separar falhas de transporte/HTTP das falhas de payload incompatível.
4. Implementar rotas Flask finas que convertam entradas HTTP em contratos do núcleo e respostas semânticas em JSON ou templates.
5. Implementar interface HTML/CSS/JavaScript com estado local de página, idioma, tema, proteção contra respostas antigas e limite visual de 5 itens.
6. Validar comportamento por testes unitários, de transporte mockado e web, medindo cobertura com pytest-cov, tempo de alternância visual abaixo de 1 segundo e navegação por teclado nos viewports definidos na especificação.

## Complexity Tracking

Nenhuma violação da constituição ou complexidade excepcional requer justificativa. A separação em núcleo e apresentação é mandatória e preferencialmente simples.
