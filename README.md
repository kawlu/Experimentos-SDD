# Spec-Driven Development — Material experimental

Este repositório reúne os materiais complementares do Trabalho de Conclusão de Curso (TCC) sobre Spec-Driven Development (SDD) com agentes de inteligência artificial. Seu objetivo é disponibilizar as evidências experimentais para consulta, conferência dos resultados e reprodução dos procedimentos descritos na monografia.

Os experimentos foram conduzidos no GitHub Copilot com duas configurações: Fusion e DeepSeek via API, integrada por meio do identificador `deepseek-chat`. A versão específica do modelo subjacente à configuração DeepSeek não foi confirmada nos registros experimentais.

## 1. Estrutura do repositório

```text
Experimentos-SDD
├── deepseek_config.json
├── Etapa 1/
│   ├── Chat Logs/
│   │   ├── Deepseek/
│   │   └── Fusion/
│   ├── Métricas/
│   ├── Projetos/
│   │   ├── Deepseek/
│   │   └── Fusion/
│   └── Prompts/
├── Etapa 2/
│   ├── Chat logs/
│   │   ├── Deepseek/
│   │   └── Fusion/
│   ├── Experimento/
│   │   ├── Deepseek/
│   │   └── Fusion/
│   ├── Métricas/
│   └── Prompt Utilizado.txt
└── LICENSE
```

Os diretórios `Etapa 1` e `Etapa 2` correspondem, respectivamente, ao primeiro e ao segundo ciclo experimental da monografia. O arquivo [`deepseek_config.json`](deepseek_config.json) contém a configuração da integração do DeepSeek.

## 2. Primeiro ciclo experimental — GitWrapper

O primeiro ciclo consiste no desenvolvimento do GitWrapper, uma aplicação voltada à consulta de recursos da API do GitHub, mediante a aplicação do fluxo de Spec-Driven Development com o GitHub Spec Kit, utilizando a interface de linha de comando `specify` (Specify CLI).

Repositório oficial do Spec Kit e da Specify CLI: [github/spec-kit](https://github.com/github/spec-kit).

O fluxo analisado compreende oito etapas: `constitution`, `specify`, `clarify`, `plan`, `checklist`, `tasks`, `analyze` e `implement`.

| Material                                                                      | Descrição                                                                                            |
| ----------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| [Prompts](<Etapa%201/Prompts/>)                                                | Enunciados e comandos utilizados nas etapas do fluxo.                                                  |
| [Chat logs - DeepSeek](<Etapa%201/Chat%20Logs/Deepseek/>)                      | Registros das interações com o DeepSeek.                                                             |
| [Chat logs - Fusion](<Etapa%201/Chat%20Logs/Fusion/>)                         | Registros das interações com o Fusion, incluindo um registro complementar de `converge_implement`. |
| [Projeto - DeepSeek](<Etapa%201/Projetos/Deepseek/>)                           | Código-fonte, testes e artefatos documentais gerados.                                                 |
| [Projeto - Fusion](<Etapa%201/Projetos/Fusion/>)                               | Código-fonte, testes e artefatos documentais gerados.                                                 |
| [Métricas - DeepSeek](<Etapa%201/M%C3%A9tricas/deepseek-speckit-metrics.csv>) | Indicadores consolidados por etapa.                                                                    |
| [Métricas - Fusion](<Etapa%201/M%C3%A9tricas/fusion-speckit-metrics.csv>)     | Indicadores consolidados por etapa.                                                                    |

Nos projetos, o diretório `.specify/` reúne os arquivos de configuração e suporte ao Spec Kit, incluindo a constituição em `.specify/memory/constitution.md`. O diretório `specs/001-gitwrapper-search/` contém a especificação, o planejamento, as tarefas, os contratos, as listas de verificação e os demais documentos produzidos durante o fluxo. As suítes de testes encontram-se em `tests/`.

Para instruções de execução, consulte os respectivos arquivos `specs/001-gitwrapper-search/quickstart.md` e `requirements.txt` de cada implementação.

## 3. Segundo ciclo experimental — Sistema de estoque

O segundo ciclo investiga a variabilidade dos artefatos produzidos a partir de um mesmo enunciado. Foram realizadas dez rodadas para cada configuração de agente, totalizando vinte execuções.

Cada rodada contém dois arquivos:

- `estoque.py`: implementação do sistema de estoque.
- `test_estoque.py`: suíte de testes produzida pelo agente na respectiva rodada.

| Material                                                                | Descrição                                        |
| ----------------------------------------------------------------------- | -------------------------------------------------- |
| [Prompt utilizado](<Etapa%202/Prompt%20Utilizado.txt>)                   | Enunciado comum às vinte rodadas.                 |
| [Chat logs — DeepSeek](<Etapa%202/Chat%20logs/Deepseek/>)               | Registros das dez rodadas do DeepSeek.             |
| [Chat logs — Fusion](<Etapa%202/Chat%20logs/Fusion/>)                   | Registros das dez rodadas do Fusion.               |
| [Experimento — DeepSeek](<Etapa%202/Experimento/Deepseek/>)             | Implementações e testes, organizados por rodada. |
| [Experimento — Fusion](<Etapa%202/Experimento/Fusion/>)                 | Implementações e testes, organizados por rodada. |
| [Métricas — DeepSeek](<Etapa%202/M%C3%A9tricas/metricas_deepseek.csv>) | Indicadores individuais das rodadas do DeepSeek.   |
| [Métricas — Fusion](<Etapa%202/M%C3%A9tricas/metricas_fusion.csv>)     | Indicadores individuais das rodadas do Fusion.     |

A correspondência entre os registros de interação e as implementações é estabelecida pela numeração das rodadas. Os testes disponibilizados foram gerados pelos próprios agentes e não constituem uma suíte de aceitação independente e padronizada.

## 4. Coleta e interpretação das métricas

Os indicadores de telemetria foram coletados manualmente a partir das informações disponibilizadas pelo GitHub Copilot em cada interação, com auxílio de inteligência artificial na consolidação dos dados em arquivos CSV.

No primeiro ciclo, a coluna `cumulative_response_time_seconds` representa a soma, em segundos, das durações reportadas para todas as respostas do agente em uma etapa, incluindo as interrompidas pelo pesquisador. O indicador não corresponde ao tempo total transcorrido na etapa, pois não contempla os intervalos entre interações nem o tempo de intervenção do pesquisador fora das respostas.

A interpretação dos indicadores e dos resultados deve considerar os critérios metodológicos e as limitações estabelecidos na monografia.

## 5. Licença

As condições de utilização e distribuição dos materiais encontram-se no arquivo [LICENSE](LICENSE).
