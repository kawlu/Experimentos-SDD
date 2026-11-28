(function (global) {
  "use strict";

  var DICTIONARIES = {
    "pt-BR": {
      "app.title": "GitWrapper",
      "app.subtitle": "Pesquise repositórios, código, issues e mais no GitHub.",
      "nav.language": "Idioma",
      "nav.theme.toLight": "Mudar para tema claro",
      "nav.theme.toDark": "Mudar para tema escuro",
      "form.term.label": "Termo de pesquisa",
      "form.term.placeholder": "Ex.: httpx",
      "form.resource.label": "Tipo de recurso",
      "form.submit": "Pesquisar",
      "form.term.required": "Informe um termo de pesquisa.",
      "resource.repositories": "Repositórios",
      "resource.code": "Código",
      "resource.commits": "Commits",
      "resource.issues": "Issues",
      "resource.pull_requests": "Pull requests",
      "resource.labels": "Labels",
      "resource.topics": "Tópicos",
      "resource.users": "Usuários",
      "results.total": "{total} resultados",
      "results.clear": "Limpar resultados",
      "results.empty": "Nenhum resultado encontrado.",
      "results.partial": "O GitHub retornou resultados parciais.",
      "results.state.open": "Aberto",
      "results.state.closed": "Fechado",
      "results.meta.stars": "estrelas",
      "results.meta.forks": "forks",
      "results.meta.language": "linguagem",
      "results.avatarFallback": "Sem avatar",
      "pagination.prev": "Anterior",
      "pagination.next": "Próxima",
      "pagination.pageOf": "Página {page} de {totalPages}",
      "loading.searching": "Pesquisando…",
      "error.validation": "Os parâmetros da pesquisa são inválidos.",
      "error.syntax": "O GitHub rejeitou a sintaxe da pesquisa.",
      "error.auth": "É necessário autenticar para esta pesquisa.",
      "error.invalidCredentials": "As credenciais do GitHub são inválidas.",
      "error.permission": "Permissão negada pelo GitHub.",
      "error.rateLimit": "Limite de requisições do GitHub atingido.",
      "error.notFound": "Recurso não encontrado.",
      "error.unavailable": "O GitHub está temporariamente indisponível.",
      "error.communication": "Não foi possível comunicar com o GitHub.",
      "error.timeout": "A requisição ao GitHub expirou.",
      "error.invalidResponse": "O GitHub retornou uma resposta inesperada.",
      "error.invalidParameter": "Um parâmetro da requisição é inválido.",
      "error.invalidResource": "Tipo de recurso desconhecido."
    },
    "en-US": {
      "app.title": "GitWrapper",
      "app.subtitle": "Search repositories, code, issues and more on GitHub.",
      "nav.language": "Language",
      "nav.theme.toLight": "Switch to light theme",
      "nav.theme.toDark": "Switch to dark theme",
      "form.term.label": "Search term",
      "form.term.placeholder": "e.g. httpx",
      "form.resource.label": "Resource type",
      "form.submit": "Search",
      "form.term.required": "Enter a search term.",
      "resource.repositories": "Repositories",
      "resource.code": "Code",
      "resource.commits": "Commits",
      "resource.issues": "Issues",
      "resource.pull_requests": "Pull requests",
      "resource.labels": "Labels",
      "resource.topics": "Topics",
      "resource.users": "Users",
      "results.total": "{total} results",
      "results.clear": "Clear results",
      "results.empty": "No results found.",
      "results.partial": "GitHub returned partial results.",
      "results.state.open": "Open",
      "results.state.closed": "Closed",
      "results.meta.stars": "stars",
      "results.meta.forks": "forks",
      "results.meta.language": "language",
      "results.avatarFallback": "No avatar",
      "pagination.prev": "Previous",
      "pagination.next": "Next",
      "pagination.pageOf": "Page {page} of {totalPages}",
      "loading.searching": "Searching…",
      "error.validation": "The search parameters are invalid.",
      "error.syntax": "GitHub rejected the search syntax.",
      "error.auth": "Authentication is required for this search.",
      "error.invalidCredentials": "The GitHub credentials are invalid.",
      "error.permission": "Permission denied by GitHub.",
      "error.rateLimit": "GitHub rate limit exceeded.",
      "error.notFound": "Resource not found.",
      "error.unavailable": "GitHub is temporarily unavailable.",
      "error.communication": "Could not communicate with GitHub.",
      "error.timeout": "The request to GitHub timed out.",
      "error.invalidResponse": "GitHub returned an unexpected response.",
      "error.invalidParameter": "A request parameter is invalid.",
      "error.invalidResource": "Unknown resource type."
    }
  };

  var current = "pt-BR";

  function t(key, params) {
    var dict = DICTIONARIES[current] || DICTIONARIES["pt-BR"];
    var template = dict[key];
    if (template === undefined) {
      template = DICTIONARIES["pt-BR"][key];
    }
    if (template === undefined) {
      return key;
    }
    if (!params) {
      return template;
    }
    return template.replace(/\{(\w+)\}/g, function (match, name) {
      return Object.prototype.hasOwnProperty.call(params, name) ? String(params[name]) : match;
    });
  }

  function apply(root) {
    var scope = root || document;
    scope.querySelectorAll("[data-i18n]").forEach(function (el) {
      el.textContent = t(el.getAttribute("data-i18n"));
    });
    scope.querySelectorAll("[data-i18n-placeholder]").forEach(function (el) {
      el.setAttribute("placeholder", t(el.getAttribute("data-i18n-placeholder")));
    });
    scope.querySelectorAll("[data-i18n-aria-label]").forEach(function (el) {
      el.setAttribute("aria-label", t(el.getAttribute("data-i18n-aria-label")));
    });
    scope.querySelectorAll("[data-i18n-title]").forEach(function (el) {
      el.setAttribute("title", t(el.getAttribute("data-i18n-title")));
    });
  }

  function setLanguage(language) {
    current = DICTIONARIES[language] ? language : "pt-BR";
    document.documentElement.setAttribute("lang", current);
    apply(document);
  }

  function getLanguage() {
    return current;
  }

  global.GitWrapperI18n = {
    t: t,
    apply: apply,
    setLanguage: setLanguage,
    getLanguage: getLanguage,
    dictionaries: DICTIONARIES
  };
})(window);
