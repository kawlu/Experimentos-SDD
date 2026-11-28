# Feature Specification: GitWrapper Search

**Feature Branch**: `001-gitwrapper-search`

**Created**: 2026-11-22

**Status**: Draft

**Input**: User description: "GitWrapper, uma biblioteca cliente Python para o módulo Search da GitHub REST API e uma interface web minimalista de consulta."

## Clarifications

### Session 2026-11-22

- Q: Como o núcleo deve receber e aplicar credenciais quando uma operação autenticada for necessária? → A: O núcleo lê o token exclusivamente de uma variável de ambiente; a interface não oferece entrada de credencial.
- Q: Como a interface deve determinar que não há uma próxima página quando o serviço externo limita o total navegável? → A: Calcular o último item navegável como o menor valor entre o total informado e o limite máximo do serviço, desabilitando a próxima página ao alcançá-lo.
- Q: Quando ocorrer um timeout, falha temporária de comunicação ou indisponibilidade do serviço, o núcleo deve repetir automaticamente a consulta antes de retornar o erro? → A: Não realizar tentativas automáticas; retornar o erro semântico imediatamente.
- Q: A interface web deve permitir que o usuário escolha ordenação e direção, ou deve usar os padrões do serviço externo? → A: A interface não exibe controles de ordenação; usa os padrões do serviço externo, enquanto o núcleo continua aceitando parâmetros compatíveis.
- Q: Quando o serviço externo informar que o limite de requisições foi atingido, que comportamento a interface deve apresentar? → A: Mostrar mensagem localizada de limite atingido, preservar o formulário, não repetir automaticamente e aguardar nova ação do usuário.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Pesquisar recursos publicamente (Priority: P1)

Como desenvolvedor consumidor, quero pesquisar repositórios ou outros recursos públicos por meio de uma interface consistente, para obter resultados estruturados sem lidar com os detalhes de comunicação com o serviço externo.

**Why this priority**: Constitui o valor central da biblioteca e viabiliza o primeiro produto utilizável.

**Independent Test**: Pode ser testada com uma consulta válida sem iniciar a interface web e confirmando a estrutura dos resultados, inclusive a contagem total e o indicador de incompletude.

**Acceptance Scenarios**:

1. **Given** um consumidor com o núcleo disponível e sem credenciais, **When** pesquisar um termo válido em repositórios, **Then** recebe resultados públicos estruturados, o total de ocorrências e o estado de completude.
2. **Given** uma consulta com página 2 e 10 itens por página, **When** os parâmetros forem válidos para o recurso, **Then** recebe apenas os itens da página solicitada dentro dos limites de capacidade do serviço.
3. **Given** um termo formado apenas por espaços, **When** a pesquisa for solicitada, **Then** a operação é rejeitada antes da consulta externa.

---

### User Story 2 - Consultar categorias diferentes na interface (Priority: P1)

Como usuário da interface web, quero escolher o tipo de recurso e pesquisar em um único local, para encontrar repositórios, código, commits, issues ou pull requests, labels, tópicos ou usuários.

**Why this priority**: Entrega a experiência principal da interface demonstrativa.

**Independent Test**: Pode ser testada selecionando cada categoria suportada, submetendo um termo válido e verificando os dados mínimos correspondentes.

**Acceptance Scenarios**:

1. **Given** nenhum tipo selecionado, **When** o usuário envia um termo válido, **Then** o sistema pesquisa repositórios e inicia na página 1.
2. **Given** uma categoria selecionada, **When** o usuário ativa o botão de pesquisa ou Enter, **Then** a pesquisa usa essa categoria e apresenta até 5 itens por página.
3. **Given** uma pesquisa válida sem correspondências, **When** a consulta termina, **Then** o contêiner apresenta um estado vazio e não um erro.

---

### User Story 3 - Navegar e limpar resultados (Priority: P2)

Como usuário da interface web, quero avançar ou retornar entre páginas e limpar os resultados, para controlar a consulta sem perder involuntariamente o termo ou a categoria selecionada.

**Why this priority**: Paginação e limpeza são essenciais para uma experiência web previsível.

**Independent Test**: Pode ser testada em conjuntos maiores que 5 itens e em pesquisas com menos de 5 itens.

**Acceptance Scenarios**:

1. **Given** um conjunto com várias páginas acessíveis, **When** o usuário avança ou retorna, **Then** o mesmo termo e categoria são preservados e a página atual é indicada.
2. **Given** a primeira ou última página disponível, **When** não houver página anterior ou posterior acessível, **Then** o controle correspondente fica desabilitado.
3. **Given** resultados exibidos, **When** o usuário ativa o botão vermelho X, **Then** o contêiner desaparece, a página volta a 1 e o formulário permanece intacto.
4. **Given** uma consulta em carregamento, **When** o usuário limpa os resultados, **Then** uma resposta tardia dessa consulta não restaura os resultados.

---

### User Story 4 - Adaptar idioma e tema (Priority: P2)

Como usuário da interface web, quero alternar idioma e tema visual, para trabalhar com conforto sem alterar a consulta ou perder os resultados.

**Why this priority**: Atende diretamente a requisitos de localização, acessibilidade visual e consistência.

**Independent Test**: Pode ser testada exibindo resultados e alternando cada preferência individualmente.

**Acceptance Scenarios**:

1. **Given** uma sessão sem preferência anterior, **When** a interface é aberta, **Then** usa Português do Brasil e tema escuro.
2. **Given** resultados em exibição, **When** o usuário altera o idioma, **Then** todos os textos da interface são atualizados sem traduzir os dados externos nem reiniciar ou repetir a consulta.
3. **Given** resultados em exibição, **When** o usuário alterna o tema, **Then** a apresentação muda imediatamente sem alterar termo, categoria ou página.
4. **Given** tema escuro ativo, **When** o controle de tema é exibido, **Then** apresenta um ícone de sol; no tema claro, apresenta uma lua.

---

### User Story 5 - Entender falhas semânticas (Priority: P2)

Como desenvolvedor consumidor ou usuário da interface, quero receber uma indicação clara da natureza da falha, para saber se devo corrigir parâmetros, obter credenciais, aguardar ou identificar uma indisponibilidade.

**Why this priority**: Evita confundir erros externos, validação e ausência de resultados.

**Independent Test**: Pode ser testada substituindo respostas externas por cenários controlados de validação, autenticação, limite, comunicação e resposta incompatível.

**Acceptance Scenarios**:

1. **Given** credenciais ausentes em uma operação pública permitida, **When** a pesquisa é executada, **Then** a consulta ocorre normalmente.
2. **Given** uma operação que exige autenticação ou credenciais inválidas, **When** o serviço rejeita a solicitação, **Then** a biblioteca informa uma necessidade ou falha de autenticação clara.
3. **Given** limite de requisições atingido ou serviço indisponível, **When** a pesquisa é feita, **Then** a biblioteca distingue os estados e a interface mostra uma mensagem compreensível no idioma atual.

---

### Edge Cases

- Termo vazio ou composto apenas por espaços deve ser rejeitado antes de solicitar dados externos.
- Página menor que 1, página maior que o limite acessível ou quantidade fora de 1 a 100 deve gerar erro de validação.
- Ordenação ou direção incompatível com o tipo de recurso deve ser rejeitada.
- Sintaxe aceita pelo campo de pesquisa, mas rejeitada pelo serviço, deve ser identificada como sintaxe de busca inválida.
- Pesquisa válida sem correspondências deve resultar em estado vazio distinto de erro e de resposta incompleta.
- Quando o total superar o limite máximo navegável do serviço, páginas além desse limite não devem ser oferecidas.
- Resposta marcada como incompleta deve ser identificável independentemente do total e da coleção recebida.
- Credenciais ausentes em operação que exige autenticação, credenciais inválidas e permissões insuficientes devem produzir estados distintos.
- Limite de requisições, timeout, falha de comunicação e indisponibilidade temporária devem produzir estados distintos.
- Resposta externa ausente ou incompatível em campos obrigatórios deve ser rejeitada sem expor detalhes sensíveis.
- Resultados com campos opcionais nulos ou ausentes devem permanecer utilizáveis e mostrar somente informações disponíveis.
- Alternar idioma ou tema durante uma pesquisa não pode alterar os critérios, cancelar silenciosamente a consulta ou trocar os resultados.
- Submissões sucessivas com termos ou categorias diferentes não podem permitir que uma resposta antiga substitua a resposta mais recente.
- Limpar durante uma consulta cancelada ou em andamento não pode permitir que uma resposta tardia restaure o contêiner.
- Navegação além da última página acessível deve ser bloqueada.
- Conjuntos com menos de 5, exatamente 5 ou mais de 5 itens devem seguir o limite visual de 5 por página.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: O núcleo da solução DEVE permitir pesquisas públicas de repositórios, código, commits, issues e pull requests, labels, tópicos e usuários.
- **FR-002**: Toda operação de pesquisa DEVE exigir um termo não vazio e rejeitar termos compostos exclusivamente por espaços.
- **FR-003**: As operações DEVEM aceitar parâmetros opcionais de paginação e ordenação compatíveis com cada categoria.
- **FR-004**: A quantidade solicitada por página DEVE aceitar somente valores de 1 a 100 no núcleo.
- **FR-005**: O núcleo DEVE retornar, para cada pesquisa válida, total de ocorrências, indicador de resultados incompletos e coleção de itens.
- **FR-006**: Os itens retornados pelo núcleo DEVEM preservar identificador, nome ou título, URL do recurso quando disponível no contrato da categoria e atributos pertinentes à categoria.
- **FR-007**: O consumidor DEVE conseguir distinguir uma coleção vazia de uma coleção incompleta.
- **FR-008**: Validação de entrada, sintaxe inválida, autenticação, permissão, limite de requisições, indisponibilidade, comunicação, timeout e incompatibilidade de resposta externa DEVEM ter categorias de erro semânticas distintas.
- **FR-009**: Consultas públicas permitidas DEVEM funcionar sem credenciais.
- **FR-010**: Operações que exigem autenticação DEVEM informar claramente essa necessidade sem tentar contornar a restrição.
- **FR-011**: O núcleo DEVE poder ser usado diretamente por scripts ou aplicações sem iniciar ou depender da interface web.
- **FR-012**: A interface DEVE utilizar somente as capacidades públicas do núcleo para realizar pesquisas.
- **FR-013**: A página inicial DEVE apresentar identificação da solução, área de pesquisa e controles de idioma e tema.
- **FR-014**: O idioma padrão inicial DEVE ser Português do Brasil e o tema padrão inicial DEVE ser escuro.
- **FR-015**: O seletor de idioma DEVE oferecer somente pt-BR e en-US e atualizar todos os textos da interface sem traduzir dados externos.
- **FR-016**: Alterar idioma ou tema DEVE preservar resultados, filtros, termo, categoria e página atual.
- **FR-017**: Idioma e tema DEVE permanecerem preservados durante toda a sessão de navegação.
- **FR-018**: O formulário DEVE exigir termo de pesquisa, oferecer todas as categorias suportadas e definir repositórios como categoria padrão.
- **FR-019**: Pesquisa por botão ou Enter DEVE iniciar na página 1.
- **FR-020**: O formulário DEVE apresentar validação localizada para termo vazio ou composto somente por espaços.
- **FR-021**: Os resultados DEVEM aparecer em contêiner separado e delimitado visualmente.
- **FR-022**: O cabeçalho do contêiner DEVE mostrar o total à esquerda e um botão X vermelho à direita.
- **FR-023**: Uma linha separadora DEVE dividir o cabeçalho da lista de resultados.
- **FR-024**: A limpeza DEVE ocultar o contêiner, reiniciar a paginação e preservar termo e categoria.
- **FR-025**: Cada página web DEVE apresentar no máximo 5 itens.
- **FR-026**: Resultados de repositórios DEVEM apresentar nome completo, descrição quando disponível e informações públicas relevantes.
- **FR-027**: Resultados de código DEVEM apresentar nome do arquivo, origem ou caminho e link para o conteúdo.
- **FR-028**: Resultados de commits DEVEM apresentar mensagem resumida, repositório associado e link para o commit.
- **FR-029**: Resultados de issues e pull requests DEVEM apresentar título, repositório, estado e identificação do tipo.
- **FR-030**: Resultados de labels DEVEM apresentar nome, descrição quando disponível e repositório associado.
- **FR-031**: Resultados de tópicos DEVEM apresentar nome e descrição quando disponível.
- **FR-032**: Resultados de usuários DEVEM apresentar nome de usuário, identificação visual quando disponível e link para o perfil.
- **FR-033**: A interface DEVE mostrar estados distintos de carregamento, sucesso com itens, ausência de itens, validação, comunicação, autenticação, limite e indisponibilidade.
- **FR-034**: Controles de paginação DEVEM permitir avançar e retornar, indicar a página atual e desabilitar direções sem destino acessível.
- **FR-035**: Navegação entre páginas DEVE respeitar o limite máximo navegável do serviço externo e não deve oferecer páginas inacessíveis.
- **FR-036**: Uma resposta antiga DEVE ser impedida de substituir os resultados de uma pesquisa ou categoria mais recente.
- **FR-037**: Alternância de tema ou idioma DEVE funcionar sem recarregar a página.
- **FR-038**: No tema escuro, o botão de tema DEVE mostrar sol e no tema claro DEVE mostrar lua.
- **FR-039**: Controles de idioma e tema DEVEM possuir fundo transparente, borda consistente com o tema, tamanho consistente e acesso por teclado.
- **FR-040**: A interface DEVE manter contraste, legibilidade, navegação por teclado e adaptação a diferentes tamanhos de tela.
- **FR-041**: Quando uma operação exigir autenticação, o núcleo DEVE ler o token exclusivamente de uma variável de ambiente; a interface web NÃO DEVE solicitar nem aceitar credenciais durante a sessão.
- **FR-042**: A interface DEVE calcular o último item navegável como o menor valor entre o total informado e o limite máximo efetivamente disponibilizado pelo serviço externo para aquela consulta, desabilitando a navegação posterior quando esse valor for alcançado. O núcleo não deve inferir esse limite durante a validação isolada de `SearchQuery`.
- **FR-043**: O núcleo NÃO DEVE repetir automaticamente consultas após timeout, falha temporária de comunicação ou indisponibilidade; deve retornar imediatamente a categoria de erro semântica correspondente.
- **FR-044**: A interface web NÃO DEVE exibir controles de ordenação ou direção; quando esses parâmetros não forem fornecidos pela interface, a consulta DEVE usar os padrões do serviço externo. O núcleo DEVE continuar aceitando parâmetros compatíveis com cada categoria.
- **FR-045**: Ao receber um limite de requisições, a interface DEVE mostrar mensagem localizada de limite atingido, preservar os critérios do formulário, NÃO DEVE repetir automaticamente a consulta e DEVE aguardar nova ação do usuário.

### Key Entities

- **Consulta de pesquisa**: Termo, categoria, página, quantidade por página, ordenação e direção. Representa os critérios do núcleo e da interface.
- **Resultado de pesquisa**: Coleção estruturada com total, indicador de completude e itens correspondentes à categoria.
- **Item de repositório**: Identificação pública, nome completo, descrição, URL e atributos públicos relevantes.
- **Item de código**: Arquivo, caminho, repositório de origem e URL do conteúdo.
- **Item de commit**: Identificação, mensagem resumida, repositório associado e URL.
- **Item de issue ou pull request**: Identificação, título, repositório, estado, tipo e URL.
- **Item de label**: Nome, descrição, repositório associado e URL.
- **Item de tópico**: Nome, descrição e referência pública quando disponível; a URL pode ser nula quando o serviço não fornecer uma referência navegável.
- **Item de usuário**: Nome de usuário, identificação visual opcional e URL do perfil.
- **Preferências de sessão**: Idioma e tema selecionados pelo usuário durante a sessão de navegação.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Em testes controlados, 100% das categorias suportadas retornam uma estrutura pesquisável com total e indicador de completude.
- **SC-002**: 95% dos usuários conseguem iniciar uma pesquisa válida e identificar o estado de sucesso ou ausência de resultados na primeira tentativa.
- **SC-003**: Nenhuma consulta pode aceitar termo vazio ou valor de quantidade fora de 1 a 100 no núcleo.
- **SC-004**: Em 100% das pesquisas web válidas, a interface exibe no máximo 5 itens por página e identifica corretamente a página atual.
- **SC-005**: Em testes automatizados, alternâncias de idioma e tema devem concluir a atualização visual em menos de 1 segundo e não devem alterar consulta, resultados ou paginação.
- **SC-006**: Limpeza durante carregamento impede 100% das respostas tardias da consulta descartada de serem exibidas.
- **SC-007**: Todas as mensagens de estado são localizadas em pt-BR e en-US e nenhum dado externo é traduzido pela interface.
- **SC-008**: Em testes de erro controlados, cada categoria semântica é distinguível e nenhuma informação sensível interna aparece na interface.
- **SC-009**: Em viewports de 320x640, 768x1024 e 1440x900, testes automatizados de teclado devem alcançar os controles de idioma, tema, pesquisa, limpeza e paginação sem perda de foco ou bloqueio por sobreposição.
- **SC-010**: O núcleo pode executar todas as pesquisas suportadas sem dependência de inicialização ou execução da interface web.

## Assumptions

- "Sessão de navegação" significa o período contínuo em que uma mesma página da aplicação permanece aberta; não exige persistência após fechar o navegador.
- O tema claro usa uma paleta inspirada no GitHub com contraste suficiente; a constituição fixa apenas a paleta escura obrigatória.
- Nenhuma credencial é necessária para recursos públicos permitidos pelo serviço externo.
- Quando necessária, a autenticação usa exclusivamente um token fornecido por variável de ambiente; a interface web não oferece entrada de credenciais.
- Quando não houver preferência anterior, idioma e tema retomam os padrões desta especificação.
- Campos opcionais de itens externos podem estar ausentes sem invalidar toda a resposta; campos obrigatórios devem ser consistentes com o contrato esperado.
- Limites de navegação seguem o limite efetivamente disponibilizado pelo serviço externo no momento da consulta.
