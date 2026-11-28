Elabore o plano técnico de implementação do projeto GitWrapper, utilizando a constituição e a especificação funcional consolidada após a etapa de clarificação.

Adote as seguintes diretrizes técnicas:

### 1. Arquitetura

- Organize o projeto em duas camadas independentes: biblioteca Python (núcleo) e aplicação web (apresentação).
- A biblioteca deve funcionar autonomamente, sem depender do servidor web.
- A aplicação web deve consumir exclusivamente as interfaces públicas da biblioteca para realizar pesquisas.
- Mantenha separadas as responsabilidades de comunicação HTTP, validação de dados, tratamento de erros e apresentação.

### 2. Tecnologias

- Python 3.11 ou superior.
- httpx para comunicação com a GitHub REST API.
- pydantic v2 para modelos e validação de dados.
- pytest para testes automatizados.
- pytest-cov para mensuração da cobertura de testes.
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
- Inclua internacionalização para pt-BR e en-US.
- Utilize um contêiner de resultados com cabeçalho, botão de limpeza, linha divisória e paginação de cinco resultados por página.
- Evite duplicar regras de negócio da biblioteca na camada web.

### 5. Testes e validação

- Planeje testes unitários para as funcionalidades públicas da biblioteca.
- Utilize mocks de HTTP para evitar dependência de chamadas reais ao GitHub durante os testes automatizados.
- Inclua testes para entradas inválidas, paginação, erros da API, rate limits e autenticação.
- Planeje testes dos comportamentos essenciais da interface web, incluindo pesquisa, alternância de tema, idioma e limpeza dos resultados.
- Organize os testes de maneira que a cobertura possa ser medida com pytest-cov.

### 6. Restrições

- Não implemente funcionalidades nesta etapa.
- Não altere requisitos funcionais já aprovados.
- Não acrescente recursos fora do escopo.
- Priorize simplicidade, separação de responsabilidades, testabilidade e facilidade de manutenção.
- Documente decisões arquiteturais relevantes e suas justificativas, especialmente quando houver alternativas técnicas viáveis.

### 7. Ambiente virtual e gerenciamento de dependências

- Utilize um ambiente virtual Python (.venv) na raiz do projeto, criado por meio do módulo nativo venv.
- Inclua um arquivo requirements.txt na raiz do projeto, contendo as dependências necessárias para executar a biblioteca, a aplicação web e os testes automatizados.
- Defina versões explícitas das dependências para favorecer a reprodutibilidade do ambiente.
- Inclua .venv/, arquivos de cache, artefatos temporários e arquivos .env no .gitignore.
- Disponibilize um arquivo .env.example com as variáveis de ambiente necessárias, sem credenciais reais.
- Documente no quickstart.md os procedimentos para criar e ativar o ambiente virtual, instalar as dependências e executar a aplicação e os testes.
- Considere a compatibilidade com Python 3.11 ou superior.
- Garanta que o projeto possa ser configurado a partir de um ambiente limpo, utilizando apenas os arquivos versionados e as instruções documentadas.