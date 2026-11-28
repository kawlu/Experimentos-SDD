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