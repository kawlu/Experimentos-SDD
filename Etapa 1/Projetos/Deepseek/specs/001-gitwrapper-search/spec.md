# Feature Specification: GitWrapper — Biblioteca de Pesquisa GitHub e Interface Web de Consulta

**Feature Branch**: `001-gitwrapper-search`

**Created**: 2026-11-22

**Status**: Draft

**Input**: User description: "Especifique os requisitos funcionais, cenários de uso, casos de borda e critérios de aceitação do projeto GitWrapper, uma solução composta por uma biblioteca cliente Python para o módulo Search da GitHub REST API e uma interface web minimalista de consulta."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Pesquisar recursos públicos pela interface web (Priority: P1)

Um usuário abre a aplicação no navegador, digita um termo de pesquisa, escolhe (ou não) o tipo de recurso e recebe uma lista paginada de resultados com informações resumidas e links diretos para o GitHub.

**Why this priority**: é o valor central da interface demonstrativa; sem ela não há produto visível para o usuário final.

**Independent Test**: abrir a aplicação, submeter um termo válido sem selecionar tipo e verificar que repositórios são listados com total de ocorrências, links e paginação de até 5 itens por página.

**Acceptance Scenarios**:

1. **Given** a aplicação aberta sem pesquisa anterior, **When** o usuário informa um termo válido e submete sem escolher tipo, **Then** o sistema consulta repositórios e exibe os resultados no tema escuro padrão.
2. **Given** um tipo de recurso selecionado, **When** o usuário submete um termo válido, **Then** os resultados correspondem à categoria escolhida e exibem as informações mínimas daquela categoria.
3. **Given** o campo de termo preenchido, **When** o usuário pressiona Enter ou aciona o botão de pesquisa, **Then** a consulta é executada e inicia na primeira página.
4. **Given** uma consulta válida sem correspondências, **When** a resposta é recebida, **Then** o contêiner exibe uma mensagem de estado vazio, sem tratá-la como erro.

---

### User Story 2 - Consumir a biblioteca programaticamente (Priority: P1)

Um desenvolvedor Python importa a biblioteca GitWrapper em um script e executa pesquisas nos oito tipos de recurso suportados (repositórios, código, commits, issues, pull requests, labels, tópicos e usuários), recebendo resultados estruturados e erros semânticos, sem iniciar qualquer servidor web.

**Why this priority**: a biblioteca é o núcleo reutilizável do produto e a base sobre a qual a interface opera.

**Independent Test**: executar um script que importe apenas o núcleo, realize uma pesquisa válida e imprima total, indicador de incompletude e itens, sem que nenhum servidor web seja iniciado.

**Acceptance Scenarios**:

1. **Given** um script que importa apenas o núcleo, **When** executa uma pesquisa válida, **Then** recebe uma estrutura com total de ocorrências, indicador de incompletude e coleção de itens do tipo solicitado.
2. **Given** um termo vazio ou composto apenas por espaços, **When** a pesquisa é solicitada, **Then** a biblioteca rejeita a operação com erro de validação específico.
3. **Given** parâmetros de paginação fora do intervalo permitido, **When** a pesquisa é solicitada, **Then** a biblioteca rejeita a operação com erro de validação específico.
4. **Given** ausência de credenciais, **When** a pesquisa é permitida publicamente pelo GitHub, **Then** a consulta é executada normalmente.
5. **Given** uma operação que exige autenticação e não há credenciais, **When** a pesquisa é solicitada, **Then** a biblioteca informa claramente a necessidade de autenticação.

---

### User Story 3 - Navegar entre páginas de resultados (Priority: P2)

Um usuário com mais de 5 resultados navega entre páginas preservando o termo, o tipo de recurso, o idioma e o tema, sem resultados duplicados entre páginas consecutivas.

**Why this priority**: sem paginação a interface só entrega os 5 primeiros itens, limitando severamente a utilidade da consulta.

**Independent Test**: executar uma pesquisa com mais de 5 resultados, avançar e retornar páginas e verificar que cada página exibe no máximo 5 itens, que a página atual é identificada e que os critérios de pesquisa permanecem.

**Acceptance Scenarios**:

1. **Given** resultados com múltiplas páginas acessíveis, **When** o usuário avança, **Then** a página seguinte é exibida com no máximo 5 itens e a página atual identificada visualmente.
2. **Given** a primeira página, **When** a interface é exibida, **Then** o controle de página anterior está desabilitado.
3. **Given** a última página acessível, **When** a interface é exibida, **Then** o controle de página seguinte está desabilitado.
4. **Given** um total de resultados superior ao limite de navegação permitido pelo GitHub, **When** a paginação é exibida, **Then** páginas inacessíveis não são apresentadas como disponíveis.
5. **Given** conjuntos estáveis de resultados, **When** o usuário navega entre páginas consecutivas, **Then** nenhum item é repetido.

---

### User Story 4 - Alternar idioma e tema sem perder o estado (Priority: P2)

Um usuário alterna entre Português do Brasil e Inglês dos Estados Unidos e entre tema escuro e claro, vendo a interface atualizar imediatamente sem perder resultados, filtros ou a página atual.

**Why this priority**: idioma e tema são requisitos explícitos de experiência e acessibilidade, mas não bloqueiam a consulta em si.

**Independent Test**: com resultados exibidos, alternar idioma e tema e verificar que todos os textos da interface mudam, os dados do GitHub permanecem no idioma original e a página atual e os resultados são preservados.

**Acceptance Scenarios**:

1. **Given** a aplicação acessada sem preferência anterior, **When** a página carrega, **Then** todos os textos são apresentados em Português do Brasil e o tema é escuro.
2. **Given** resultados exibidos, **When** o usuário alterna o idioma, **Then** todos os textos da interface (títulos, campos, botões, mensagens, estados de carregamento, erros e paginação) são traduzidos imediatamente, sem nova consulta e sem alterar dados ou página atual.
3. **Given** o tema escuro ativo, **When** o usuário aciona o controle de tema, **Then** o tema claro é aplicado imediatamente, o ícone passa a ser uma lua e os resultados permanecem.
4. **Given** o tema claro ativo, **When** o usuário aciona o controle de tema, **Then** o tema escuro é aplicado imediatamente e o ícone passa a ser um sol.
5. **Given** idioma ou tema selecionado, **When** o usuário continua navegando na mesma sessão, **Then** a preferência é preservada.

---

### User Story 5 - Limpar resultados e tratar falhas com clareza (Priority: P3)

Um usuário limpa os resultados exibidos ou recebe uma falha (validação, comunicação, autenticação, limite de requisições, indisponibilidade) e vê uma mensagem clara no idioma selecionado, sem que respostas tardias restaurem resultados descartados.

**Why this priority**: melhora o controle e a confiança do usuário, mas depende das histórias anteriores para existir.

**Independent Test**: executar uma pesquisa, limpar os resultados e verificar que o contêiner desaparece, a paginação reinicia e o termo e a categoria permanecem; simular falhas e verificar mensagens específicas.

**Acceptance Scenarios**:

1. **Given** resultados exibidos, **When** o usuário aciona o botão vermelho de limpeza, **Then** o contêiner é ocultado, a paginação reinicia e o termo digitado e a categoria selecionada são preservados.
2. **Given** uma consulta em andamento, **When** o usuário limpa os resultados, **Then** uma resposta tardia dessa consulta não restaura os resultados descartados.
3. **Given** uma falha de comunicação, autenticação ou limite de requisições, **When** a consulta falha, **Then** a interface apresenta uma mensagem apropriada no idioma selecionado e a biblioteca disponibiliza o erro semântico correspondente.

---

### Edge Cases

| # | Condição | Comportamento esperado |
|---|----------|------------------------|
| EC-01 | Termo vazio ou composto apenas por espaços | Rejeitado com erro de validação; nenhuma consulta é enviada; mensagem no idioma selecionado |
| EC-02 | Página menor que 1, quantidade por página fora de 1–100 ou combinação `página × quantidade por página` superior a 1000 | Rejeitado com erro de validação específico |
| EC-03 | Critério de ordenação incompatível com o tipo de recurso | Rejeitado com erro de validação específico, indicando a incompatibilidade |
| EC-04 | Sintaxe de pesquisa rejeitada pelo GitHub (HTTP 422 com indicação de erro de sintaxe) | Erro semântico de sintaxe de busca inválida; interface exibe mensagem correspondente. Respostas 422 sem indicação de sintaxe são tratadas como erro de validação de entrada |
| EC-05 | Pesquisa válida sem resultados | Estado vazio no contêiner; não é tratado como falha |
| EC-06 | Total de resultados superior ao limite de paginação acessível da API | Apenas páginas acessíveis são oferecidas; nenhuma página inacessível é apresentada como disponível; o total de páginas considera no máximo 1000 resultados |
| EC-07 | Resposta marcada como incompleta pelo GitHub | Indicador de incompletude é exposto ao consumidor e distinguível de pesquisa sem ocorrências; a interface mantém os itens recebidos e exibe aviso não bloqueante de resultados parciais |
| EC-08 | Pesquisa que exige autenticação sem credenciais disponíveis | Erro semântico de autenticação necessária; interface informa a necessidade |
| EC-09 | Credenciais inválidas ou permissões insuficientes | Erros semânticos distintos para credenciais inválidas e permissões insuficientes |
| EC-10 | Limite de requisições atingido (HTTP 403 com `Retry-After` ou HTTP 429) | Erro semântico de limite atingido, sem novas tentativas automáticas; instante de nova tentativa exposto quando informado; interface exibe mensagem apropriada |
| EC-11 | Falha de comunicação, timeout ou indisponibilidade temporária | Erros semânticos distintos para timeout, falha de comunicação e indisponibilidade do serviço; timeout padrão de 10 segundos por requisição, configurável |
| EC-12 | Resposta externa inválida ou com dados obrigatórios ausentes | Erro semântico de resposta incompatível com o contrato esperado |
| EC-13 | Resultados com campos opcionais nulos ou ausentes | Item é exibido com as informações disponíveis, sem falha |
| EC-14 | Alteração do tema durante ou após uma pesquisa | Tema muda imediatamente; resultados, filtros e página preservados; nenhuma nova consulta |
| EC-15 | Alteração do idioma durante ou após uma pesquisa | Textos mudam imediatamente; dados do GitHub permanecem no idioma original; nenhuma nova consulta |
| EC-16 | Solicitações sucessivas com termos ou categorias diferentes | Apenas o resultado da solicitação mais recente é exibido; a paginação reinicia na primeira página; o botão de pesquisa permanece desabilitado enquanto houver consulta em andamento |
| EC-17 | Limpeza de resultados durante uma consulta em andamento | Contêiner oculto; resposta tardia descartada |
| EC-18 | Tentativa de navegar além da última página acessível | Navegação bloqueada; controle desabilitado; nenhuma consulta inválida é enviada |
| EC-19 | Pesquisa com menos de 5 resultados | Apenas os itens disponíveis são exibidos |
| EC-20 | Pesquisa com exatamente 5 resultados | Uma única página com 5 itens; controles de navegação desabilitados |
| EC-21 | Pesquisa com mais de 5 resultados | Múltiplas páginas de até 5 itens, dentro dos limites da API |

## Clarifications

### Session 2026-11-22

- Q: Quando o GitHub sinaliza que a resposta está incompleta (`incomplete_results`), como a biblioteca e a interface devem reagir? → A: Expor o indicador ao consumidor e exibir aviso não bloqueante na interface, mantendo os itens recebidos.
- Q: Como a interface deve se comportar enquanto uma consulta está em andamento? → A: Manter os resultados anteriores visíveis com indicador de carregamento e desabilitar o botão de pesquisa até a conclusão.
- Q: Como a interface deve calcular e apresentar a paginação, dado que a API limita a navegação a 1000 resultados? → A: Total de páginas = `0` quando não há resultados e `ceil(min(total, 1000) / 5)` caso contrário, exibindo "Página X de Y".
- Q: Como a biblioteca deve tratar o limite de requisições atingido (HTTP 403/429 com `Retry-After`)? → A: Falhar imediatamente com erro semântico de limite atingido, expondo o instante de nova tentativa quando informado.
- Q: Qual deve ser o tempo limite padrão de cada requisição HTTP da biblioteca? → A: 10 segundos por requisição, configurável pelo consumidor.

## Requirements *(mandatory)*

### Functional Requirements — Núcleo da biblioteca

- **FR-001**: A biblioteca MUST permitir pesquisas nos oito tipos de recurso suportados: repositórios, código, commits, issues, pull requests, labels, tópicos e usuários.
- **FR-002**: Toda operação de pesquisa MUST exigir termo não vazio, com no máximo 256 caracteres, aplicando `strip()` antes da validação e rejeitando entradas compostas exclusivamente por espaços em branco.
- **FR-003**: Toda operação MUST aceitar parâmetros opcionais de paginação, ordenação e direção da ordenação, respeitando as opções permitidas para cada recurso; os padrões MUST ser `page=1`, `per_page=30` e `order=desc`.
- **FR-004**: A biblioteca MUST permitir selecionar a página e a quantidade de resultados por página, aceitando página maior ou igual a 1, de 1 a 100 itens por página e exigindo que `page × per_page` não exceda 1000.
- **FR-005**: Toda operação MUST retornar uma estrutura consistente contendo total de resultados encontrados, indicador de resultados incompletos e coleção de itens do recurso pesquisado.
- **FR-006**: Cada item retornado MUST preservar identificador, nome ou título, URL do recurso e os demais atributos pertinentes ao tipo pesquisado.
- **FR-007**: O consumidor MUST conseguir distinguir resultados incompletos de pesquisas sem ocorrências.
- **FR-007a**: Quando o indicador de incompletude estiver ativo, a interface MUST manter os itens recebidos e exibir aviso não bloqueante de resultados parciais, no idioma selecionado, sem tratá-lo como erro.
- **FR-008**: A biblioteca MUST distinguir semanticamente as dez categorias de falha: (1) validação de entrada, (2) sintaxe de busca inválida, (3) autenticação necessária, (4) credenciais inválidas, (5) permissões insuficientes, (6) limite de requisições atingido, (7) indisponibilidade do serviço, (8) timeout, (9) falha de comunicação e (10) resposta externa incompatível com o contrato esperado. As categorias (3) e (4) MUST ser erros distintos, assim como (8) e (9).
- **FR-009**: A ausência de credenciais MUST NOT impedir consultas públicas permitidas pelo GitHub.
- **FR-010**: Operações que exijam autenticação MUST informar claramente essa necessidade.
- **FR-011**: A biblioteca MUST NOT tentar contornar restrições de acesso impostas pelo serviço, o que inclui não repetir requisições automaticamente, não alterar parâmetros para obter resultados além do limite de 1000 e não recorrer a endpoints não documentados.
- **FR-011a**: Ao receber indicação de limite de requisições atingido, a biblioteca MUST falhar imediatamente com o erro semântico correspondente, sem novas tentativas automáticas, e MUST expor o instante de nova tentativa quando informado pelo serviço, como `datetime` com fuso UTC.
- **FR-011b**: Cada requisição HTTP MUST ter tempo limite padrão de 10 segundos, configurável pelo consumidor; o esgotamento do tempo limite MUST produzir o erro semântico de timeout.
- **FR-012**: A biblioteca MUST poder ser utilizada por scripts Python sem iniciar a aplicação web.

### Functional Requirements — Interface web

- **FR-013**: A página inicial MUST apresentar barra de navegação superior e área principal de pesquisa minimalista inspirada na experiência visual do GitHub, conforme os tokens visuais definidos em `contracts/ui-contract.md`.
- **FR-014**: A barra de navegação MUST apresentar a identificação do GitWrapper e, no canto direito, o seletor de idioma e o botão de tema.
- **FR-015**: O seletor de idioma MUST oferecer `pt-BR` e `en-US`, com `pt-BR` como padrão.
- **FR-016**: A alteração de idioma MUST atualizar imediatamente todos os textos da interface, incluindo títulos, campos, botões, mensagens, estados de carregamento, erros e controles de paginação.
- **FR-017**: A alteração de idioma MUST NOT apagar resultados, modificar filtros, reiniciar a paginação ou disparar nova pesquisa. A alternância de tema segue a mesma restrição, conforme FR-049.
- **FR-018**: Dados retornados pelo GitHub MUST permanecer em seu idioma original.
- **FR-019**: O botão de tema MUST alternar entre tema escuro e claro imediatamente, sem recarregar a página ou perder resultados, sem reiniciar a paginação e sem disparar nova pesquisa.
- **FR-020**: O botão de tema MUST exibir ícone de sol quando o tema ativo for escuro e ícone de lua quando o tema ativo for claro.
- **FR-021**: Os controles de idioma e tema MUST ter fundo transparente, borda na cor do botão neutro do tema ativo, dimensões e alinhamento consistentes, e MUST ser acessíveis por teclado.
- **FR-022**: As preferências de idioma e tema MUST ser preservadas durante a sessão de navegação.
- **FR-023**: O formulário MUST conter campo obrigatório de termo e seletor opcional de tipo de recurso com oito opções (repositórios, código, commits, issues, pull requests, labels, tópicos e usuários), correspondentes aos oito valores do enum `ResourceType`.
- **FR-024**: Repositórios MUST ser a categoria padrão quando nenhum tipo for selecionado.
- **FR-025**: A pesquisa MUST ser acionável por botão ou pela tecla Enter.
- **FR-026**: Uma nova pesquisa MUST iniciar automaticamente na primeira página.
- **FR-027**: O formulário MUST impedir consultas com termos vazios ou apenas com espaços, exibindo mensagem de validação no idioma selecionado.
- **FR-028**: Todos os resultados MUST ser apresentados em contêiner visualmente delimitado, separado da área de pesquisa.
- **FR-029**: O cabeçalho do contêiner MUST exibir o total de resultados à esquerda e um botão com ícone "X" vermelho à direita, separados da lista por linha horizontal.
- **FR-030**: O botão de limpeza MUST ocultar o contêiner, remover os resultados e reiniciar a paginação, preservando o termo digitado e a categoria selecionada.
- **FR-031**: A lista MUST exibir no máximo 5 resultados por página, organizados verticalmente com separação visual entre itens.
- **FR-032**: Cada resultado MUST apresentar título ou nome, link direto para o recurso no GitHub e informações resumidas pertinentes ao tipo pesquisado.
- **FR-033**: As informações mínimas por categoria MUST ser: repositórios — nome completo, descrição quando disponível, quantidade de estrelas e linguagem principal quando disponíveis; código — nome do arquivo, caminho completo e repositório de origem (ambos obrigatórios) e link para o conteúdo; commits — mensagem resumida, repositório associado e link para o commit; issues e pull requests — título, repositório, estado e identificação do tipo (rótulo "issue" ou "pull request"); labels — nome, descrição quando disponível e repositório associado; tópicos — nome e descrição quando disponível; usuários — nome de usuário, avatar quando disponível (com fallback para um marcador neutro quando ausente) e link para o perfil.
- **FR-034**: Quando houver menos de 5 resultados, apenas os itens disponíveis MUST ser exibidos; quando não houver resultados, uma mensagem apropriada MUST ser apresentada no interior do contêiner.
- **FR-035**: A paginação MUST ser apresentada na parte inferior do contêiner, com controles de avançar e retornar, identificação visual da página atual e primeira página selecionada após nova pesquisa.
- **FR-035a**: O total de páginas MUST ser calculado como `0` quando o total de resultados for `0` e, caso contrário, como `ceil(min(total de resultados, 1000) / 5)`; a página atual MUST ser exibida no formato "Página X de Y" no idioma selecionado.
- **FR-036**: A navegação MUST preservar termo, tipo de recurso, idioma e tema.
- **FR-037**: Os controles de paginação MUST ser desabilitados quando não houver página anterior ou posterior acessível.
- **FR-038**: A paginação MUST respeitar os limites de resultados disponibilizados pela GitHub REST API, sem apresentar páginas inacessíveis como disponíveis.
- **FR-039**: A navegação MUST NOT apresentar resultados duplicados em páginas consecutivas quando a API retornar conjuntos estáveis.
- **FR-040**: A interface MUST comunicar visualmente os estados de carregamento, pesquisa concluída com resultados, pesquisa concluída sem resultados, erro de validação, falha de comunicação, autenticação necessária, limite de requisições atingido e indisponibilidade temporária do GitHub. Durante uma consulta em andamento, a interface MUST manter os resultados anteriores visíveis com indicador de carregamento e MUST desabilitar o botão de pesquisa até a conclusão da consulta. O mapeamento entre esses estados e os estados visuais do contrato de interface está definido em `contracts/ui-contract.md`.
- **FR-041**: Todas as mensagens da interface MUST respeitar o idioma selecionado.
- **FR-042**: A interface MUST realizar pesquisas exclusivamente por meio das funcionalidades públicas do núcleo, sem duplicar regras de negócio nem comunicar-se diretamente com a API do GitHub.
- **FR-043**: Uma resposta tardia de consulta cujos resultados foram limpos MUST NOT restaurar os resultados descartados.
- **FR-044**: A interface MUST descartar resultados de solicitações anteriores quando uma nova solicitação for concluída.

### Functional Requirements — Experiência visual e acessibilidade

- **FR-045**: O tema escuro MUST ser o padrão inicial e utilizar as cores: navbar `#010409`, fundo principal `#0D1117`, superfícies e cartões `#151B23`, texto principal `#F0F6FC`, texto secundário `#9198A1`, botão de destaque `#238636`, botão neutro `#212830`.
- **FR-046**: O tema claro MUST utilizar a paleta definida em `contracts/ui-contract.md` §5, preservando contraste, legibilidade e consistência visual com a identidade do GitHub.
- **FR-047**: O contêiner de resultados MUST apresentar delimitação visual, cabeçalho, linha divisória, lista de itens e controles de paginação consistentes com o tema selecionado.
- **FR-048**: A interface MUST manter legibilidade, contraste adequado, navegação por teclado e adaptação a diferentes tamanhos de tela, incluindo largura de 320 px sem rolagem horizontal.
- **FR-049**: A alternância de tema ou idioma MUST NOT modificar resultados, reiniciar a paginação ou disparar nova consulta, conforme FR-017 e FR-019.

### Key Entities

- **Consulta de pesquisa**: termo, tipo de recurso, página, quantidade por página, critério de ordenação e direção; representa a intenção do usuário ou do consumidor programático.
- **Resultado de pesquisa**: total de ocorrências, indicador de incompletude e coleção de itens; representa a resposta padronizada de qualquer tipo de recurso.
- **Item de resultado**: identificador, nome ou título, URL e atributos específicos do tipo (descrição, repositório de origem, estado, tipo de item, identificação visual, mensagem resumida).
- **Erro semântico**: categoria de falha distinguível (validação, sintaxe, autenticação necessária, credenciais inválidas, permissões, limite de requisições, indisponibilidade, timeout, comunicação, contrato incompatível) com mensagem compreensível.
- **Preferências de sessão**: idioma selecionado e tema ativo, preservados durante a sessão de navegação.
- **Estado da interface**: carregamento, com resultados, vazio, validação, falha de comunicação, autenticação necessária, limite atingido, indisponibilidade.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Um usuário consegue executar uma pesquisa completa (digitar termo, submeter e ver resultados) em menos de 30 segundos a partir da abertura da página, com o overhead da camada web sobre a chamada ao núcleo inferior a 50 ms por requisição.
- **SC-002**: 100% das pesquisas válidas nos oito tipos de recurso retornam total de ocorrências, indicador de incompletude e itens estruturados.
- **SC-003**: 100% das entradas inválidas (termo vazio, termo com mais de 256 caracteres, página fora do intervalo, quantidade por página fora de 1–100, `page × per_page` acima de 1000, ordenação incompatível) são rejeitadas com erro específico e compreensível.
- **SC-004**: Cada uma das dez categorias de falha externa é distinguível por consumidores programáticos e mapeada para uma mensagem de interface correspondente: validação, sintaxe, autenticação necessária, credenciais inválidas, permissões, limite de requisições, indisponibilidade, timeout, comunicação e contrato incompatível.
- **SC-005**: O total de páginas exibido corresponde a `0` quando não há resultados e a `ceil(min(total, 1000) / 5)` caso contrário, e a página atual é sempre identificada como "Página X de Y" no idioma selecionado.
- **SC-006**: Toda requisição HTTP encerra em no máximo 10 segundos por padrão (ou no valor configurado), produzindo erro semântico de timeout quando excedido.
- **SC-007**: Toda página de resultados exibe no máximo 5 itens, e nenhuma página inacessível é oferecida como disponível.
- **SC-008**: Alternar idioma ou tema preserva 100% dos resultados, filtros e página atual, sem disparar nova consulta.
- **SC-009**: 100% dos textos da interface são traduzidos ao alternar entre `pt-BR` e `en-US`, sem chaves ausentes em nenhum dos dois idiomas, enquanto os dados do GitHub permanecem inalterados.
- **SC-010**: Um script que importa apenas o núcleo obtém resultados estruturados sem iniciar qualquer servidor web.
- **SC-011**: A interface mantém contraste e legibilidade adequados nos dois temas e permanece operável apenas por teclado em todas as funções principais.
- **SC-012**: Limpar resultados durante uma consulta em andamento nunca resulta em resultados restaurados por resposta tardia.

## Assumptions

- O GitHub é a única fonte de dados; a disponibilidade e os limites de requisição são impostos externamente e não podem ser contornados.
- Consultas públicas são permitidas sem credenciais; credenciais, quando existirem, são fornecidas pelo ambiente do consumidor e nunca pela interface web.
- O limite de navegação acessível é de 1000 resultados por consulta, conforme imposto pela GitHub REST API para o módulo Search; a interface apenas reflete esse limite.
- "Sessão de navegação" significa a sessão do navegador em curso; não há requisito de persistência entre sessões ou entre dispositivos.
- A paleta do tema claro é a definida em `contracts/ui-contract.md` §5, preservando contraste e consistência com a identidade do GitHub.
- A interface é demonstrativa e não oferece autenticação de usuários finais, criação/edição de recursos, armazenamento persistente ou funcionalidades administrativas.
- O conteúdo retornado pela API não é traduzido automaticamente.
- A interface consome apenas a API pública do núcleo, conforme a constituição do projeto.

## Dependencies

- Disponibilidade do módulo Search da GitHub REST API para os oito tipos de recurso.
- Credenciais opcionais fornecidas pelo ambiente para operações que exijam autenticação.
- Conformidade com a constituição do projeto (separação núcleo/interface, stack obrigatória, tratamento tipado de erros, testes offline).

## Out of Scope

- Autenticação de usuários finais via OAuth na interface web.
- Criação, edição ou remoção de recursos no GitHub.
- Operações de outros módulos da GitHub REST API além de Search.
- Armazenamento persistente de pesquisas ou resultados.
- Funcionalidades administrativas ou gerenciamento de contas.
- Reprodução integral da interface ou das funcionalidades do site GitHub.
- Tradução automática do conteúdo retornado pela API.
- Frameworks frontend complexos ou pipelines de build Node.js.

## Clarifications Needed

Nenhuma ambiguidade bloqueante remanescente. As decisões confirmadas estão registradas em `## Clarifications`; as demais decisões de menor impacto permanecem em Assumptions.
