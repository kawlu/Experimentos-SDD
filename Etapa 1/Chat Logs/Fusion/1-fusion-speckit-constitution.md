User: /speckit-constitution

O projeto se chamará **GitWrapper**, uma biblioteca cliente em Python para consumo da GitHub REST API, acompanhada de uma interface web minimalista para demonstração de suas funcionalidades.

Estabeleça os seguintes princípios arquiteturais, tecnológicos e de qualidade como regras obrigatórias para todo o ciclo de desenvolvimento.

### I. Separação de responsabilidades e independência do núcleo

- O núcleo do GitWrapper deve ser independente da camada de apresentação web, concentrando a comunicação HTTP, os modelos de dados, as regras de domínio e o tratamento de exceções.
- O núcleo deve poder ser importado e utilizado diretamente por scripts, testes ou outras aplicações Python, sem inicializar servidores web ou carregar dependências da interface.
- A interface web deve consumir as funcionalidades públicas do núcleo, sem duplicar regras de negócio ou implementar diretamente a comunicação com a GitHub REST API.
- As dependências entre componentes devem preservar essa separação de responsabilidades.

### II. Stack tecnológica obrigatória

- **Linguagem:** Python 3.11 ou superior, com anotações de tipo obrigatórias em todas as assinaturas públicas.
- **Comunicação HTTP:** utilização exclusiva da biblioteca `httpx` para requisições HTTP externas.
- **Modelagem e validação:** utilização de `pydantic` v2 para contratos de entrada, parâmetros de consulta e respostas estruturadas.
- **Interface web:** servidor web leve desenvolvido em Python, disponibilizando uma interface minimalista em HTML, CSS e JavaScript padrão.
- **Frontend:** proibida a utilização de frameworks frontend complexos ou pipelines de build dependentes de Node.js.
Bibliotecas auxiliares podem ser utilizadas desde que não contrariem essas restrições e tenham sua necessidade justificada no planejamento técnico.

### III. Resiliência, segurança e tratamento de erros

- Falhas de comunicação, timeouts, respostas inválidas, parâmetros incorretos, erros de autenticação, limites de requisição e recursos inexistentes devem ser tratados explicitamente.
- Exceções originadas da biblioteca HTTP não devem ser propagadas diretamente aos consumidores do núcleo. Devem ser convertidas em uma hierarquia própria de exceções tipadas do GitWrapper.
- A camada web deve apresentar mensagens de erro compreensíveis, sem expor informações internas sensíveis.
- Credenciais e tokens de acesso devem ser obtidos exclusivamente por variáveis de ambiente, sem valores fixos no código-fonte.
- Informações sensíveis não devem ser expostas em logs, mensagens de erro ou respostas da interface.

### IV. Qualidade e verificabilidade

- Toda funcionalidade implementada deve possuir testes unitários automatizados utilizando `pytest`.
- Os testes unitários devem executar sem acesso à rede externa, utilizando mocks HTTP para simular respostas, falhas e condições excepcionais da API.
- Devem ser verificados tanto os cenários de sucesso quanto os principais cenários de erro.
- Os contratos de dados e as interfaces públicas devem ser testáveis independentemente da camada web.
- A validação funcional não deve depender exclusivamente de testes produzidos pelo próprio agente implementador.

### V. Governança e rastreabilidade SDD

- A especificação deve orientar a implementação, e não ser produzida retrospectivamente para justificar decisões de código.
- Toda funcionalidade implementada deve possuir rastreabilidade com requisitos documentados, planejamento técnico e tarefas correspondentes.
- Nenhuma decisão arquitetural ou tecnológica pode contrariar os princípios estabelecidos nesta constituição.
- Ambiguidades e conflitos relevantes devem ser resolvidos nas etapas de especificação, clarificação e planejamento, antes da implementação.
- Mudanças que afetem requisitos ou decisões arquiteturais devem ser refletidas nos artefatos correspondentes.
- A implementação somente deve começar após a conclusão dos portões de qualidade previstos no fluxo completo do Spec-Kit.
Esta constituição deve funcionar como referência normativa para todas as etapas posteriores do desenvolvimento do GitWrapper.

Copilot: Read skill [speckit-constitution]()
Completed with input: {"skill":"speckit-constitution"}

I’ll resolve the active template, inspect any project hooks, then update only the constitution.

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\.specify"
}

Find files matching `{.specify/extensions.yml,.specify/memory/constitution.md,.specify/scripts/pow...`

Requested chat rename
Completed with input: {
  "automatic": true,
  "title": "GitWrapper constitution"
}

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\.specify\\memory\\constitution.md"
}

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\.specify\\extensions.yml"
}
Tool execution failed: Path does not exist

Find files matching `README*`

Ran terminal command: Set-Location 'C:\Users\lucas\Área de Trabalho\Programação\Faculdade\Github-api-spec - 2'; & '.\.specify\scripts\powershell\resolve-template.ps1' constitution-template -Json

Edit []()
Completed with input: "*** Begin Patch\n*** Update File: C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\.specify\\memory\\constitution.md\n@@\n-# [PROJECT_NAME] Constitution\n-<!-- Example: Spec Constitution, TaskFlow Constitution, etc. -->\n+# GitWrapper Constitution\n+\n+<!--\n+Sync Impact Report:\n+- Version change: 0.0.0 -> 1.0.0\n+- Modified principles: None (initial constitution replacement)\n+- Added sections: Core Principles; Architectural and Technological Constraints;\n+  Development Workflow and Quality Gates; Governance\n+- Removed sections: Placeholder principles and sections\n+- Follow-up TODOs:\n+  - TODO(RATIFICATION_DATE): Original adoption date is unknown.\n+-->\n \n ## Core Principles\n \n-### [PRINCIPLE_1_NAME]\n-<!-- Example: I. Library-First -->\n-[PRINCIPLE_1_DESCRIPTION]\n-<!-- Example: Every feature starts as a standalone library; Libraries must be self-contained, independently testable, documented; Clear purpose required - no organizational-only libraries -->\n-\n-### [PRINCIPLE_2_NAME]\n-<!-- Example: II. CLI Interface -->\n-[PRINCIPLE_2_DESCRIPTION]\n-<!-- Example: Every library exposes functionality via CLI; Text in/out protocol: stdin/args → stdout, errors → stderr; Support JSON or human-readable formats -->\n-\n-### [PRINCIPLE_3_NAME]\n-<!-- Example: III. Test-First (NON-NEGOTIABLE) -->\n-[PRINCIPLE_3_DESCRIPTION]\n-<!-- Example: TDD mandatory: Tests written → User approved → Tests fail → Then implement; Red-Green-Refactor cycle strictly enforced -->\n-\n-### [PRINCIPLE_4_NAME]\n-<!-- Example: IV. Integration Testing -->\n-[PRINCIPLE_4_DESCRIPTION]\n-<!-- Example: Focus areas requiring integration tests: New library contract tests, Contract changes, In-service communication, Shared schemas -->\n-\n-### [PRINCIPLE_5_NAME]\n-<!-- Example: V. Observability, VI. Versioning & Breaking Changes, VII. Simplicity -->\n-[PRINCIPLE_5_DESCRIPTION]\n-<!-- Example: Text I/O ensures debuggability; Structured logging required; Or: MAJOR.MINOR.BUILD format; Or: Keep simple -->\n-\n-## [SECTION_2_NAME]\n-<!-- Example: Additional Constraints, Security Requirements, Performance Standards, etc. -->\n-\n-[SECTION_2_CONTENT]\n-<!-- Example: Technology stack requirements, compliance standards, deployment policies, etc. -->\n-\n-## [SECTION_3_NAME]\n-<!-- Example: Development Workflow, Review Process, Quality Gates, etc. -->\n-\n-[SECTION_3_CONTENT]\n-<!-- Example: Code review requirements, testing gates, deployment approval process, etc. -->\n+### I. Separation of Responsibilities and Core Independence\n+\n+The GitWrapper core MUST be independent of the web presentation layer. It MUST contain\n+HTTP communication, data models, domain rules, and typed exception handling. The core\n+MUST be importable and usable directly by Python scripts, tests, and other applications\n+without starting a web server or loading presentation dependencies.\n+\n+The web interface MUST consume only the public functionality of the core. It MUST NOT\n+duplicate business rules or communicate directly with the GitHub REST API. Dependency\n+direction MUST preserve this separation.\n+\n+### II. Mandatory Technology Stack\n+\n+GitWrapper MUST use Python 3.11 or newer and MUST provide type annotations in every public\n+signature. External HTTP communication MUST use `httpx` exclusively. Pydantic v2 MUST be\n+used for input contracts, query parameters, and structured responses.\n+\n+The web interface MUST use a lightweight Python web server and minimal HTML, CSS, and\n+standard JavaScript. Complex frontend frameworks and Node.js-dependent build pipelines\n+MUST NOT be used. Auxiliary libraries are permitted only when necessary and explicitly\n+justified in the technical plan.\n+\n+### III. Resilience, Security, and Error Handling\n+\n+Communication failures, timeouts, invalid responses, invalid parameters, authentication\n+errors, rate limits, and missing resources MUST be handled explicitly. HTTP-library\n+exceptions MUST NOT escape the core; they MUST be translated into a GitWrapper-specific\n+typed exception hierarchy.\n+\n+The web layer MUST present understandable error messages without exposing sensitive\n+internals. Credentials and access tokens MUST be obtained exclusively from environment\n+variables and MUST NOT be hard-coded. Sensitive information MUST NOT appear in logs,\n+error messages, or web responses.\n+\n+### IV. Quality and Verifiability\n+\n+Every implemented feature MUST have automated unit tests using `pytest`. Unit tests MUST\n+run without external network access and MUST mock HTTP responses, failures, and exceptional\n+API conditions. Success and principal error scenarios MUST be covered. Public contracts\n+and interfaces MUST be testable independently of the web layer.\n+\n+Functional validation MUST NOT rely exclusively on tests produced by the implementation\n+agent.\n+\n+### V. SDD Governance and Traceability\n+\n+The specification MUST guide implementation and MUST NOT be written retrospectively to\n+rationalize implementation decisions. Every implemented feature MUST be traceable to a\n+documented requirement, technical plan, and corresponding task.\n+\n+No architectural or technological decision MAY contradict this constitution. Relevant\n+ambiguities and conflicts MUST be resolved during specification, clarification, and\n+planning before implementation. Changes to requirements or architectural decisions MUST\n+be reflected in the corresponding artifacts.\n+\n+Implementation MUST NOT begin until all quality gates in the complete Spec Kit flow have\n+passed. This constitution is normative for all subsequent GitWrapper development.\n+\n+## Architectural and Technological Constraints\n+\n+The core and web boundaries in Principles I and II are mandatory system constraints.\n+All implementation artifacts MUST identify any external dependency, justify it against\n+the mandatory stack, and avoid introducing alternatives that conflict with this\n+constitution.\n+\n+## Development Workflow and Quality Gates\n+\n+Features MUST follow Spec Kit in specification, clarification, planning, task creation,\n+and implementation order. Pull requests or equivalent reviews MUST verify requirement\n+traceability, architecture compliance, test coverage, and security constraints before\n+approval.\n+\n+Validation MUST include successful behavior, mocked communication failures, invalid\n+parameters, authentication failures, rate-limit responses, missing resources, and\n+sensitive-data exposure checks.\n \n ## Governance\n-<!-- Example: Constitution supersedes all other practices; Amendments require documentation, approval, migration plan -->\n-\n-[GOVERNANCE_RULES]\n-<!-- Example: All PRs/reviews verify compliance; Complexity must be justified; Use [GUIDANCE_FILE] for runtime development guidance -->\n-\n-**Version**: [CONSTITUTION_VERSION] | **Ratified**: [RATIFICATION_DATE] | **Last Amended**: [LAST_AMENDED_DATE]\n-<!-- Example: Version: 2.1.1 | Ratified: 2025-06-13 | Last Amended: 2025-07-16 -->\n+\n+This constitution supersedes all other project practices when a conflict exists.\n+Amendments require a documented proposal, recorded version increment, synchronized\n+artifacts, and approval through the project review process. The project MUST apply semantic\n+versioning to constitutional changes:\n+\n+- MAJOR: a backward-incompatible removal or redefinition of governance or principles.\n+- MINOR: a new principle or section, or materially expanded mandatory guidance.\n+- PATCH: clarification, correction, or other non-semantic refinement.\n+\n+Compliance review MUST occur for every feature specification, technical plan, task list,\n+implementation review, and pull request. Any unresolved exception MUST be documented,\n+approved, and reflected in the relevant specification artifacts before implementation.\n+\n+**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): Original adoption date is unknown | **Last Amended**: 2026-11-22\n*** End Patch\n"
Tool execution failed: Failed to apply patch: Error: Failed to find expected lines in C:\Users\lucas\Área de Trabalho\Programação\Faculdade\Github-api-spec - 2\.specify\memory\constitution.md:
# [PROJECT_NAME] Constitution
<!-- Example: Spec Constitution, TaskFlow Constitution, etc. -->

## Core Principles

### [PRINCIPLE_1_NAME]
<!-- Example: I. Library-First -->
[PRINCIPLE_1_DESCRIPTION]
<!-- Example: Every feature starts as a standalone library; Libraries must be self-contained, independently testable, documented; Clear purpose required - no organizational-only libraries -->

### [PRINCIPLE_2_NAME]
<!-- Example: II. CLI Interface -->
[PRINCIPLE_2_DESCRIPTION]
<!-- Example: Every library exposes functionality via CLI; Text in/out protocol: stdin/args → stdout, errors → stderr; Support JSON or human-readable formats -->

### [PRINCIPLE_3_NAME]
<!-- Example: III. Test-First (NON-NEGOTIABLE) -->
[PRINCIPLE_3_DESCRIPTION]
<!-- Example: TDD mandatory: Tests written → User approved → Tests fail → Then implement; Red-Green-Refactor cycle strictly enforced -->

### [PRINCIPLE_4_NAME]
<!-- Example: IV. Integration Testing -->
[PRINCIPLE_4_DESCRIPTION]
<!-- Example: Focus areas requiring integration tests: New library contract tests, Contract changes, In-service communication, Shared schemas -->

### [PRINCIPLE_5_NAME]
<!-- Example: V. Observability, VI. Versioning & Breaking Changes, VII. Simplicity -->
[PRINCIPLE_5_DESCRIPTION]
<!-- Example: Text I/O ensures debuggability; Structured logging required; Or: MAJOR.MINOR.BUILD format; Or: Keep simple -->

## [SECTION_2_NAME]
<!-- Example: Additional Constraints, Security Requirements, Performance Standards, etc. -->

[SECTION_2_CONTENT]
<!-- Example: Technology stack requirements, compliance standards, deployment policies, etc. -->

## [SECTION_3_NAME]
<!-- Example: Development Workflow, Review Process, Quality Gates, etc. -->

[SECTION_3_CONTENT]
<!-- Example: Code review requirements, testing gates, deployment approval process, etc. -->

## Governance
<!-- Example: Constitution supersedes all other practices; Amendments require documentation, approval, migration plan -->

[GOVERNANCE_RULES]
<!-- Example: All PRs/reviews verify compliance; Complexity must be justified; Use [GUIDANCE_FILE] for runtime development guidance -->

**Version**: [CONSTITUTION_VERSION] | **Ratified**: [RATIFICATION_DATE] | **Last Amended**: [LAST_AMENDED_DATE]
<!-- Example: Version: 2.1.1 | Ratified: 2025-06-13 | Last Amended: 2025-07-16 -->

Edit []()

The constitution is drafted; I’m validating placeholders, version metadata, and final structure before reporting it complete.

Read []()
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec - 2\\.specify\\memory\\constitution.md"
}

Search for `\[ALL_CAPS_IDENTIFIER\]|\[PROJECT_NAME\]|\[PRINCIPLE_[0-9]_NAME\]|\[PRINCIPLE...`

Find files matching `.specify/extensions.yml`

Updated [constitution.md]().

- **Version:** `1.0.0`
- **Bump rationale:** Initial constitution replacing the template placeholders.
- **Deferred TODO:** Original ratification date remains unknown.
- **Suggested commit:** `docs: establish GitWrapper constitution v1.0.0`
- No extension hooks were configured.