# Phase 0: Research

## Biblioteca independente e arquitetura de pacotes

- **Decision**: separar `gitwrapper/` e `web/` em pacotes Python distintos. O núcleo exporá `GitWrapperClient` e modelos tipados, sem importações Flask.
- **Rationale**: corresponde diretamente à independência mandatória da constituição e permite uso em scripts e testes sem inicializar um servidor.
- **Alternatives considered**: pacote único com módulo opcional Flask (rejeitado por acoplamento); FastAPI (rejeitado porque Flask é suficiente e preferido pela especificação).

## Transporte HTTP

- **Decision**: usar `httpx.Client` com `base_url=https://api.github.com`, timeout explícito e `GITHUB_TOKEN` opcional em `Authorization: Bearer <token>`. Não implementar retries.
- **Rationale**: `httpx` é obrigatório, permite mock de transporte e diferencia timeout, falha de rede e respostas HTTP. Ler o token somente do ambiente atende segurança.
- **Alternatives considered**: `requests` (conflita com a constituição); retry com backoff (proibido pela clarificação); entrada de token pela interface (proibida).

## Modelagem e validação

- **Decision**: Pydantic v2 para `SearchQuery`, `SearchResult` e entidades por categoria. O campo `term` será trimado e rejeitado se vazio; página mínima 1; `per_page` entre 1 e 100; pares de ordenação/direção validados por categoria.
- **Rationale**: a validação concentra-se no núcleo e gera mensagens estáveis antes de qualquer chamada externa.
- **Alternatives considered**: validação manual em serviços (mais dispersa); validação apenas na web (violaria FR-002 e FR-004).

## Categorias e adaptação da resposta

- **Decision**: mapear cada categoria para o endpoint GitHub Search correspondente e usar adaptadores por entidade. Itens obrigatórios seguem o modelo da categoria; campos opcionais permanecem `None`.
- **Rationale**: preserva contratos consistentes e mantém detalhes externos fora da interface.
- **Alternatives considered**: retornar o JSON bruto da GitHub (contrato inconsistente e acoplamento a campos externos); um item genérico sem distinção (não atenderia FR-006).

## Paginação

- **Decision**: o núcleo usa `page` e `per_page` enviados à API. Quando o serviço informa `total_count`, o núcleo preserva o total e `incomplete_results`. A web usa `per_page=5` e calcula o último item navegável como `min(total_count, service_navigation_limit)`, usando o limite efetivamente retornado ou configurado para a consulta.
- **Rationale**: o limite máximo navegável pode variar conforme o serviço e a consulta; o mínimo evita oferecer páginas além do limite efetivo.
- **Alternatives considered**: seguir apenas `total_count` (poderia oferecer páginas além do limite); corrigir o limite dentro do núcleo (a web precisa do limite de navegação, mas o núcleo deve preservar capacidade genérica).

## Hierarquia de erros

- **Decision**: criar `GitWrapperError` como base e subclasses semânticas para validação, sintaxe de busca, autenticação ausente, credenciais inválidas, permissão insuficiente, rate limit, timeout, comunicação, indisponibilidade, recurso incompatível e resposta incompatível.
- **Rationale**: permite que web e consumidores distingam estados sem inspeção de exceções HTTP.
- **Alternatives considered**: repassar `httpx.HTTPStatusError` (violaria constituição); um único `SearchError` com códigos (menos explícito e menos testável).

## Mapeamento HTTP

- **Decision**: status 401 sem credencial ou com credencial inválida será diferenciado pelo contexto de envio e mensagem da API; 403 será permission ou rate limit conforme cabeçalhos e payload; 422 será syntax ou input incompatível conforme payload; 5xx/503 será indisponibilidade; erros de transporte serão timeout ou communication.
- **Rationale**: mantém categorias semânticas sem expor resposta interna sensível.
- **Alternatives considered**: mapeamento apenas por status (não distingue rate limit de permissão); incluir payload bruto no cliente web (risco de exposição).

## Interface web

- **Decision**: Flask renderiza o shell e fornece uma rota de pesquisa JSON usada por JavaScript nativo. JavaScript guarda linguagem e tema durante a sessão da página, usa um contador de requisições ou ID de consulta para ignorar respostas antigas e cancela visualmente resultados antigos ao limpar.
- **Rationale**: mantém a aplicação mínima, evita duplicação de regras e resolve corridas entre consultas e limpeza.
- **Alternatives considered**: renderização completa no servidor (mais simples, mas prejudicaria atualização rápida e estados de carregamento); frontend framework (proibido).

## Dependências reproduzíveis

- **Decision**: fixar versões principais em `requirements.txt`, incluir Flask, httpx, Pydantic v2, pytest e pytest-cov; criar `.venv` por `python -m venv .venv`.
- **Pinned baseline**: `httpx==0.28.1`, `pydantic==2.10.6`, `Flask==3.1.0`, `pytest==8.3.5`, `pytest-cov==6.0.0`, `python-dotenv==1.0.1`.
- **Rationale**: o ambiente limpo exige reprodução previsível e a constituição exige dependências explícitas.
- **Alternatives considered**: ranges ou última versão (menos reproduzíveis); Poetry/Pipenv (não exigidos e aumentariam complexidade).
