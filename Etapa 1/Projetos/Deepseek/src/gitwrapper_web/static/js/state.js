(function (global) {
  "use strict";

  var PER_PAGE = 5;
  var MAX_RESULTS = 1000;

  var state = {
    term: "",
    resource: "repositories",
    page: 1,
    totalPages: 0,
    total: null,
    incomplete: false,
    items: [],
    status: "idle",
    errorCode: null,
    requestId: 0,
    language: "pt-BR",
    theme: "dark"
  };

  function computeTotalPages(total) {
    if (!total || total <= 0) {
      return 0;
    }
    return Math.ceil(Math.min(total, MAX_RESULTS) / PER_PAGE);
  }

  function getState() {
    return state;
  }

  function nextRequestId() {
    state.requestId += 1;
    return state.requestId;
  }

  function isCurrent(requestId) {
    return requestId === state.requestId;
  }

  function startLoading() {
    state.status = "loading";
    state.errorCode = null;
    return nextRequestId();
  }

  function applySuccess(requestId, payload) {
    if (!isCurrent(requestId)) {
      return false;
    }
    state.total = payload.total;
    state.incomplete = Boolean(payload.incomplete);
    state.items = payload.items || [];
    state.page = payload.page;
    state.totalPages = payload.total_pages;
    state.status = state.items.length > 0 ? "success" : "empty";
    state.errorCode = null;
    return true;
  }

  function applyError(requestId, errorCode) {
    if (!isCurrent(requestId)) {
      return false;
    }
    state.status = "error";
    state.errorCode = errorCode;
    return true;
  }

  function reset() {
    state.status = "idle";
    state.errorCode = null;
    state.items = [];
    state.total = null;
    state.incomplete = false;
    state.page = 1;
    state.totalPages = 0;
    nextRequestId();
  }

  function setSearch(term, resource) {
    state.term = term;
    state.resource = resource;
    state.page = 1;
  }

  function setPage(page) {
    state.page = page;
  }

  function setPreferences(language, theme) {
    state.language = language;
    state.theme = theme;
  }

  global.GitWrapperState = {
    PER_PAGE: PER_PAGE,
    MAX_RESULTS: MAX_RESULTS,
    computeTotalPages: computeTotalPages,
    getState: getState,
    nextRequestId: nextRequestId,
    isCurrent: isCurrent,
    startLoading: startLoading,
    applySuccess: applySuccess,
    applyError: applyError,
    reset: reset,
    setSearch: setSearch,
    setPage: setPage,
    setPreferences: setPreferences
  };
})(window);
