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

Requested chat rename
Completed with input: {
  "title": "GitWrapper constitution",
  "automatic": true
}

Ran terminal command: Get-ChildItem -Force .specify; Write-Output "---"; Test-Path .specify\extensions.yml; Write-Output "---"; Test-Path .specify\memory\constitution.md

Ran terminal command: Get-ChildItem .specify\scripts\powershell | Select-Object Name; Write-Output "---"; Get-Content .specify\memory\constitution.md

Ran terminal command: .specify\scripts\powershell\resolve-template.ps1 constitution-template -Json

Ran terminal command: Get-ChildItem -Force | Select-Object Name; Write-Output "---"; Get-ChildItem .specify\templates | Select-Object Name

"Create File" failed
Completed with input: {
  "path": "C:\\Users\\lucas\\Área de Trabalho\\Programação\\Faculdade\\Github-api-spec (Deepseek)\\.specify\\memory\\constitution.md",
  "file_text": "<!--\nSync Impact Report\n==================\nVersion change: (unratified template) → 1.0.0\nBump rationale: Ratificação inicial da constituição do GitWrapper. O documento anterior era\napenas o scaffold do template, sem princípios definidos; a adoção inicial é publicada como 1.0.0.\n\nModified principles:\n  - [PRINCIPLE_1_NAME] → I. Separação de Responsabilidades e Independência do Núcleo\n  - [PRINCIPLE_2_NAME] → II. Stack Tecnológica Obrigatória\n  - [PRINCIPLE_3_NAME] → III. Resiliência, Segurança e Tratamento de Erros\n  - [PRINCIPLE_4_NAME] → IV. Qualidade e Verificabilidade\n  - [PRINCIPLE_5_NAME] → V. Governança e Rastreabilidade SDD\n\nAdded sections:\n  - Restrições Adicionais (dependências auxiliares, configuração e segredos)\n  - Fluxo de Desenvolvimento e Portões de Qualidade\n\nRemoved sections:\n  - Nenhuma (o scaffold não continha seções específicas do projeto)\n\nDeferred TODOs:\n  - Nenhum. A data de ratificação foi fixada em 2026-11-22 (data desta adoção inicial).\n-->\n\n# GitWrapper Constitution\n\n## Core Principles\n\n### I. Separação de Responsabilidades e Independência do Núcleo\n\nO núcleo do GitWrapper MUST ser independente da camada de apresentação web e concentrar\nexclusivamente a comunicação HTTP, os modelos de dados, as regras de domínio e o tratamento de\nexceções.\n\n- O núcleo MUST poder ser importado e utilizado diretamente por scripts, testes ou outras\n  aplicações Python, sem inicializar servidores web ou carregar dependências da interface.\n- A interface web MUST consumir apenas as funcionalidades públicas do núcleo; ela MUST NOT\n  duplicar regras de negócio nem implementar diretamente a comunicação com a GitHub REST API.\n- As dependências entre componentes MUST preservar essa separação: o núcleo MUST NOT importar\n  módulos da camada web, e a camada web MUST depender do núcleo apenas por sua API pública.\n\n**Rationale**: um núcleo isolado é reutilizável, testável sem servidor e evolui sem acoplar a\nbiblioteca a uma interface descartável.\n\n### II. Stack Tecnológica Obrigatória\n\nA stack abaixo é normativa para todo o projeto.\n\n- **Linguagem:** Python 3.11 ou superior, com anotações de tipo obrigatórias em todas as\n  assinaturas públicas.\n- **Comunicação HTTP:** uso exclusivo da biblioteca `httpx` para requisições HTTP externas.\n- **Modelagem e validação:** uso de `pydantic` v2 para contratos de entrada, parâmetros de\n  consulta e respostas estruturadas.\n- **Interface web:** servidor web leve em Python, servindo uma interface minimalista em HTML,\n  CSS e JavaScript padrão.\n- **Frontend:** proibido o uso de frameworks frontend complexos ou pipelines de build\n  dependentes de Node.js.\n- Bibliotecas auxiliares MUST NOT contrariar essas restrições e MUST ter sua necessidade\n  justificada no planejamento técnico.\n\n**Rationale**: restrições explícitas de stack evitam divergência entre planejamento e código e\nmantêm o projeto leve e auditável.\n\n### III. Resiliência, Segurança e Tratamento de Erros\n\n- Falhas de comunicação, timeouts, respostas inválidas, parâmetros incorretos, erros de\n  autenticação, limites de requisição e recursos inexistentes MUST ser tratados explicitamente.\n- Exceções originadas da biblioteca HTTP MUST NOT ser propagadas diretamente aos consumidores do\n  núcleo; elas MUST ser convertidas em uma hierarquia própria de exceções tipadas do GitWrapper.\n- A camada web MUST apresentar mensagens de erro compreensíveis, sem expor informações internas\n  sensíveis.\n- Credenciais e tokens de acesso MUST ser obtidos exclusivamente por variáveis de ambiente, sem\n  valores fixos no código-fonte.\n- Informações sensíveis MUST NOT ser expostas em logs, mensagens de erro ou respostas da\n  interface.\n\n**Rationale**: consumidores precisam de falhas previsíveis e tipadas, e a superfície pública não\npode vazar segredos nem detalhes internos.\n\n### IV. Qualidade e Verificabilidade\n\n- Toda funcionalidade implementada MUST possuir testes unitários automatizados com `pytest`.\n- Os testes unitários MUST executar sem acesso à rede externa, usando mocks HTTP para simular\n  respostas, falhas e condições excepcionais da API.\n- Cenários de sucesso e os principais cenários de erro MUST ser verificados.\n- Os contratos de dados e as interfaces públicas MUST ser testáveis independentemente da camada\n  web.\n- A validação funcional MUST NOT depender exclusivamente de testes produzidos pelo próprio agente\n  implementador.\n\n**Rationale**: testes determinísticos e offline tornam a verificação reprodutível e impedem que a\nqualidade dependa de disponibilidade ou de autoria dos testes.\n\n### V. Governança e Rastreabilidade SDD\n\n- A especificação MUST orientar a implementação; ela MUST NOT ser produzida retrospectivamente\n  para justificar decisões de código.\n- Toda funcionalidade implementada MUST ter rastreabilidade com requisitos documentados,\n  planejamento técnico e tarefas correspondentes.\n- Nenhuma decisão arquitetural ou tecnológica pode contrariar os princípios desta constituição.\n- Ambiguidades e conflitos relevantes MUST ser resolvidos nas etapas de especificação,\n  clarificação e planejamento, antes da implementação.\n- Mudanças que afetem requisitos ou decisões arquiteturais MUST ser refletidas nos artefatos\n  correspondentes.\n- A implementação MUST começar somente após a conclusão dos portões de qualidade previstos no\n  fluxo completo do Spec-Kit.\n\n**Rationale**: rastreabilidade e portões explícitos impedem implementação sem contrato e mantêm\nos artefatos como fonte de verdade.\n\n## Restrições Adicionais\n\n- O projeto é composto por uma biblioteca cliente Python para a GitHub REST API (GitWrapper) e\n  uma interface web minimalista de demonstração; a interface é consumidora, não parte do núcleo.\n- Dependências auxiliares MUST ser registradas no planejamento técnico com justificativa e MUST\n  respeitar os limites da Stack Tecnológica Obrigatória.\n- Configuração sensível MUST ser lida de variáveis de ambiente; arquivos de exemplo MUST conter\n  apenas nomes de variáveis, nunca valores reais.\n- Qualquer desvio de um princípio MUST ser registrado como exceção justificada no planejamento\n  técnico e aprovado antes da implementação.\n\n## Fluxo de Desenvolvimento e Portões de Qualidade\n\n- O fluxo Spec-Kit MUST ser seguido na ordem: especificação → clarificação → planejamento →\n  tarefas → implementação.\n- A implementação MUST NOT iniciar antes de existirem requisitos documentados, planejamento\n  técnico e tarefas correspondentes.\n- Toda revisão MUST verificar conformidade com os cinco princípios; violações MUST ser corrigidas\n  ou formalmente justificadas antes da integração.\n- A suíte de testes unitários MUST passar sem rede externa antes de qualquer entrega.\n- A validação funcional MUST incluir verificação independente dos testes do implementador.\n\n## Governance\n\nEsta constituição substitui quaisquer outras práticas do projeto e é a referência normativa para\ntodas as etapas de desenvolvimento do GitWrapper.\n\n- **Emendas**: qualquer alteração MUST ser proposta com justificativa, impacto nos artefatos\n  afetados e plano de migração; a emenda MUST ser aprovada antes de entrar em vigor.\n- **Versionamento**: a versão segue SemVer — MAJOR para remoção ou redefinição incompatível de\n  princípios/governança, MINOR para novo princípio ou orientação materialmente expandida, PATCH\n  para esclarecimentos e correções não semânticas.\n- **Revisão de conformidade**: toda revisão de código e de artefatos MUST verificar aderência aos\n  princípios; complexidade ou desvio MUST ser justificado.\n- **Rastreabilidade**: mudanças em requisitos ou decisões arquiteturais MUST ser refletidas em\n  especificação, planejamento e tarefas correspondentes.\n\n**Version**: 1.0.0 | **Ratified**: 2026-11-22 | **Last Amended**: 2026-11-22\n"
}
Tool execution failed: Path already exists

Ran terminal command: $p = '.specify\memory\constitution.md'; $c = Get-Content -Raw -Encoding UTF8 $p; Set-Content -Path $p -Value $c -Encoding UTF8; Write-Output "ok"

Edit []()

Ran terminal command: $p = '.specify\memory\constitution.md'; $c = Get-Content -Raw -Encoding UTF8 $p; Write-Output ("brackets: " + ([regex]::Matches($c,'\[[A-Z_0-9]+\]').Count)); Write-Output ("trailing ws lines: " + (($c -split "`n" | Where-Object { $_ -match '\s+$' }).Count)); Write-Output ("lines: " + ($c -split "`n").Count); Select-String -Path $p -Pattern '^\*\*Version\*\*'

Ran terminal command: $p = '.specify\memory\constitution.md'; $c = Get-Content -Raw -Encoding UTF8 $p; [regex]::Matches($c,'\[[A-Z_0-9]+\]') | ForEach-Object { $_.Value }; Write-Output "---"; ($c -split "`n") | Select-String -Pattern '\s+$' | ForEach-Object { "[" + $_.Line + "]" }

Ran terminal command: $p = '.specify\memory\constitution.md'; $c = Get-Content -Raw -Encoding UTF8 $p; $c = $c -replace "`r`n","`n"; $c = ($c -split "`n" | ForEach-Object { $_.TrimEnd() }) -join "`n"; $c = $c.TrimEnd() + "`n"; [System.IO.File]::WriteAllText((Resolve-Path $p), $c, (New-Object System.Text.UTF8Encoding($false))); Write-Output "done"

Ran terminal command: $p = '.specify\memory\constitution.md'; $c = Get-Content -Raw -Encoding UTF8 $p; Write-Output ("trailing ws: " + (($c -split "`n" | Where-Object { $_ -match '\s+$' }).Count)); Write-Output ("CRLF: " + ($c -match "`r")); Get-Content $p -TotalCount 30

A constituição do **GitWrapper** foi ratificada em [.specify/memory/constitution.md](</C:/Users/lucas/Área de Trabalho/Programação/Faculdade/Github-api-spec (Deepseek)/.specify/memory/constitution.md>).

**Versão:** 1.0.0 (adoção inicial — o arquivo anterior era apenas o scaffold do template, sem princípios definidos; por isso a primeira publicação é MAJOR 1.0.0).

**Princípios registrados:**
1. Separação de Responsabilidades e Independência do Núcleo
2. Stack Tecnológica Obrigatória (Python 3.11+, `httpx`, `pydantic` v2, frontend sem Node.js)
3. Resiliência, Segurança e Tratamento de Erros (hierarquia própria de exceções, segredos via env)
4. Qualidade e Verificabilidade (`pytest`, mocks HTTP, testes offline)
5. Governança e Rastreabilidade SDD

**Seções adicionais:** Restrições Adicionais e Fluxo de Desenvolvimento e Portões de Qualidade. A seção Governance define emendas, versionamento SemVer e revisão de conformidade.

**Validação:** nenhum placeholder pendente, datas em ISO (`2026-11-22`), sem espaços à direita, terminologia normativa (MUST/MUST NOT).

**Pendências:** nenhuma. A data de ratificação foi fixada na data desta adoção; ajuste se houver uma data oficial anterior.

**Mensagem de commit sugerida:**
```
docs: ratify GitWrapper constitution v1.0.0 (5 principles + governance)
```

**Next Actions** — intenções não relacionadas à governança, não executadas:
- Definir a especificação funcional da biblioteca e da interface web → `/speckit-specify`
- Planejar a arquitetura técnica (módulos do núcleo, servidor web leve, dependências auxiliares) → `/speckit-plan` (após a especificação)