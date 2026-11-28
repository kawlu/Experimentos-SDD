<!--
Sync Impact Report
==================
Version change: (unratified template) → 1.0.0
Bump rationale: Ratificação inicial da constituição do GitWrapper. O documento anterior era
apenas o scaffold do template, sem princípios definidos; a adoção inicial é publicada como 1.0.0.

Modified principles:
  - [PRINCIPLE_1_NAME] → I. Separação de Responsabilidades e Independência do Núcleo
  - [PRINCIPLE_2_NAME] → II. Stack Tecnológica Obrigatória
  - [PRINCIPLE_3_NAME] → III. Resiliência, Segurança e Tratamento de Erros
  - [PRINCIPLE_4_NAME] → IV. Qualidade e Verificabilidade
  - [PRINCIPLE_5_NAME] → V. Governança e Rastreabilidade SDD

Added sections:
  - Restrições Adicionais (dependências auxiliares, configuração e segredos)
  - Fluxo de Desenvolvimento e Portões de Qualidade

Removed sections:
  - Nenhuma (o scaffold não continha seções específicas do projeto)

Deferred TODOs:
  - Nenhum. A data de ratificação foi fixada em 2026-11-22 (data desta adoção inicial).
-->

# GitWrapper Constitution

## Core Principles

### I. Separação de Responsabilidades e Independência do Núcleo

O núcleo do GitWrapper MUST ser independente da camada de apresentação web e concentrar
exclusivamente a comunicação HTTP, os modelos de dados, as regras de domínio e o tratamento de
exceções.

- O núcleo MUST poder ser importado e utilizado diretamente por scripts, testes ou outras
  aplicações Python, sem inicializar servidores web ou carregar dependências da interface.
- A interface web MUST consumir apenas as funcionalidades públicas do núcleo; ela MUST NOT
  duplicar regras de negócio nem implementar diretamente a comunicação com a GitHub REST API.
- As dependências entre componentes MUST preservar essa separação: o núcleo MUST NOT importar
  módulos da camada web, e a camada web MUST depender do núcleo apenas por sua API pública.

**Rationale**: um núcleo isolado é reutilizável, testável sem servidor e evolui sem acoplar a
biblioteca a uma interface descartável.

### II. Stack Tecnológica Obrigatória

A stack abaixo é normativa para todo o projeto.

- **Linguagem:** Python 3.11 ou superior, com anotações de tipo obrigatórias em todas as
  assinaturas públicas.
- **Comunicação HTTP:** uso exclusivo da biblioteca `httpx` para requisições HTTP externas.
- **Modelagem e validação:** uso de `pydantic` v2 para contratos de entrada, parâmetros de
  consulta e respostas estruturadas.
- **Interface web:** servidor web leve em Python, servindo uma interface minimalista em HTML,
  CSS e JavaScript padrão.
- **Frontend:** proibido o uso de frameworks frontend complexos ou pipelines de build
  dependentes de Node.js.
- Bibliotecas auxiliares MUST NOT contrariar essas restrições e MUST ter sua necessidade
  justificada no planejamento técnico.

**Rationale**: restrições explícitas de stack evitam divergência entre planejamento e código e
mantêm o projeto leve e auditável.

### III. Resiliência, Segurança e Tratamento de Erros

- Falhas de comunicação, timeouts, respostas inválidas, parâmetros incorretos, erros de
  autenticação, limites de requisição e recursos inexistentes MUST ser tratados explicitamente.
- Exceções originadas da biblioteca HTTP MUST NOT ser propagadas diretamente aos consumidores do
  núcleo; elas MUST ser convertidas em uma hierarquia própria de exceções tipadas do GitWrapper.
- A camada web MUST apresentar mensagens de erro compreensíveis, sem expor informações internas
  sensíveis.
- Credenciais e tokens de acesso MUST ser obtidos exclusivamente por variáveis de ambiente, sem
  valores fixos no código-fonte.
- Informações sensíveis MUST NOT ser expostas em logs, mensagens de erro ou respostas da
  interface.

**Rationale**: consumidores precisam de falhas previsíveis e tipadas, e a superfície pública não
pode vazar segredos nem detalhes internos.

### IV. Qualidade e Verificabilidade

- Toda funcionalidade implementada MUST possuir testes unitários automatizados com `pytest`.
- Os testes unitários MUST executar sem acesso à rede externa, usando mocks HTTP para simular
  respostas, falhas e condições excepcionais da API.
- Cenários de sucesso e os principais cenários de erro MUST ser verificados.
- Os contratos de dados e as interfaces públicas MUST ser testáveis independentemente da camada
  web.
- A validação funcional MUST NOT depender exclusivamente de testes produzidos pelo próprio agente
  implementador.

**Rationale**: testes determinísticos e offline tornam a verificação reprodutível e impedem que a
qualidade dependa de disponibilidade ou de autoria dos testes.

### V. Governança e Rastreabilidade SDD

- A especificação MUST orientar a implementação; ela MUST NOT ser produzida retrospectivamente
  para justificar decisões de código.
- Toda funcionalidade implementada MUST ter rastreabilidade com requisitos documentados,
  planejamento técnico e tarefas correspondentes.
- Nenhuma decisão arquitetural ou tecnológica pode contrariar os princípios desta constituição.
- Ambiguidades e conflitos relevantes MUST ser resolvidos nas etapas de especificação,
  clarificação e planejamento, antes da implementação.
- Mudanças que afetem requisitos ou decisões arquiteturais MUST ser refletidas nos artefatos
  correspondentes.
- A implementação MUST começar somente após a conclusão dos portões de qualidade previstos no
  fluxo completo do Spec-Kit.

**Rationale**: rastreabilidade e portões explícitos impedem implementação sem contrato e mantêm
os artefatos como fonte de verdade.

## Restrições Adicionais

- O projeto é composto por uma biblioteca cliente Python para a GitHub REST API (GitWrapper) e
  uma interface web minimalista de demonstração; a interface é consumidora, não parte do núcleo.
- Dependências auxiliares MUST ser registradas no planejamento técnico com justificativa e MUST
  respeitar os limites da Stack Tecnológica Obrigatória.
- Configuração sensível MUST ser lida de variáveis de ambiente; arquivos de exemplo MUST conter
  apenas nomes de variáveis, nunca valores reais.
- Qualquer desvio de um princípio MUST ser registrado como exceção justificada no planejamento
  técnico e aprovado antes da implementação.

## Fluxo de Desenvolvimento e Portões de Qualidade

- O fluxo Spec-Kit MUST ser seguido na ordem: especificação → clarificação → planejamento →
  tarefas → implementação.
- A implementação MUST NOT iniciar antes de existirem requisitos documentados, planejamento
  técnico e tarefas correspondentes.
- Toda revisão MUST verificar conformidade com os cinco princípios; violações MUST ser corrigidas
  ou formalmente justificadas antes da integração.
- A suíte de testes unitários MUST passar sem rede externa antes de qualquer entrega.
- A validação funcional MUST incluir verificação independente dos testes do implementador.

## Governance

Esta constituição substitui quaisquer outras práticas do projeto e é a referência normativa para
todas as etapas de desenvolvimento do GitWrapper.

- **Emendas**: qualquer alteração MUST ser proposta com justificativa, impacto nos artefatos
  afetados e plano de migração; a emenda MUST ser aprovada antes de entrar em vigor.
- **Versionamento**: a versão segue SemVer — MAJOR para remoção ou redefinição incompatível de
  princípios/governança, MINOR para novo princípio ou orientação materialmente expandida, PATCH
  para esclarecimentos e correções não semânticas.
- **Revisão de conformidade**: toda revisão de código e de artefatos MUST verificar aderência aos
  princípios; complexidade ou desvio MUST ser justificado.
- **Rastreabilidade**: mudanças em requisitos ou decisões arquiteturais MUST ser refletidas em
  especificação, planejamento e tarefas correspondentes.

**Version**: 1.0.0 | **Ratified**: 2026-11-22 | **Last Amended**: 2026-11-22
