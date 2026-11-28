(function (global) {
  "use strict";

  var LANGUAGE_KEY = "gitwrapper.language";
  var THEME_KEY = "gitwrapper.theme";

  var State = global.GitWrapperState;
  var Api = global.GitWrapperApi;
  var Render = global.GitWrapperRender;
  var I18n = global.GitWrapperI18n;
  var Theme = global.GitWrapperTheme;

  var form;
  var termInput;
  var resourceSelect;
  var searchButton;
  var formError;
  var clearButton;
  var prevButton;
  var nextButton;
  var languageSelect;
  var themeButton;

  function readStorage(key, fallback) {
    try {
      return sessionStorage.getItem(key) || fallback;
    } catch (error) {
      return fallback;
    }
  }

  function writeStorage(key, value) {
    try {
      sessionStorage.setItem(key, value);
    } catch (error) {
      /* sessionStorage indisponível */
    }
  }

  function refresh() {
    Render.renderResults(State.getState());
  }

  function setBusy(busy) {
    searchButton.disabled = busy;
  }

  function showFormError(visible) {
    formError.hidden = !visible;
  }

  function runSearch(page) {
    var state = State.getState();
    var requestId = State.startLoading();
    State.setPage(page);
    setBusy(true);
    refresh();

    Api.search({ term: state.term, resource: state.resource, page: page })
      .then(function (response) {
        if (!State.isCurrent(requestId)) {
          return;
        }
        if (response.ok) {
          State.applySuccess(requestId, response.body);
        } else {
          State.applyError(requestId, response.body && response.body.error_code);
        }
      })
      .catch(function (error) {
        if (error && error.name === "AbortError") {
          return;
        }
        State.applyError(requestId, "communication_error");
      })
      .then(function () {
        if (State.isCurrent(requestId)) {
          setBusy(false);
          refresh();
        }
      });
  }

  function onSubmit(event) {
    event.preventDefault();
    var term = (termInput.value || "").trim();
    if (!term) {
      showFormError(true);
      return;
    }
    showFormError(false);
    State.setSearch(term, resourceSelect.value);
    runSearch(1);
  }

  function onClear() {
    Api.abort();
    State.reset();
    setBusy(false);
    refresh();
  }

  function onPrev() {
    var state = State.getState();
    if (state.page > 1) {
      runSearch(state.page - 1);
    }
  }

  function onNext() {
    var state = State.getState();
    if (state.page < state.totalPages) {
      runSearch(state.page + 1);
    }
  }

  function onLanguageChange() {
    var language = languageSelect.value;
    I18n.setLanguage(language);
    State.setPreferences(language, Theme.getTheme());
    writeStorage(LANGUAGE_KEY, language);
    refresh();
  }

  function onThemeToggle() {
    var theme = Theme.toggle();
    State.setPreferences(I18n.getLanguage(), theme);
    writeStorage(THEME_KEY, theme);
  }

  function onKeydown(event) {
    if (event.key === "Escape") {
      onClear();
    }
  }

  function init() {
    form = document.getElementById("search-form");
    termInput = document.getElementById("term");
    resourceSelect = document.getElementById("resource");
    searchButton = document.getElementById("search-button");
    formError = document.getElementById("form-error");
    clearButton = document.getElementById("clear-results");
    prevButton = document.getElementById("prev-page");
    nextButton = document.getElementById("next-page");
    languageSelect = document.getElementById("language");
    themeButton = document.getElementById("theme-toggle");

    var language = readStorage(LANGUAGE_KEY, "pt-BR");
    if (language !== "pt-BR" && language !== "en-US") {
      language = "pt-BR";
    }
    languageSelect.value = language;
    I18n.setLanguage(language);

    var theme = Theme.restore();
    State.setPreferences(language, theme);

    form.addEventListener("submit", onSubmit);
    clearButton.addEventListener("click", onClear);
    prevButton.addEventListener("click", onPrev);
    nextButton.addEventListener("click", onNext);
    languageSelect.addEventListener("change", onLanguageChange);
    themeButton.addEventListener("click", onThemeToggle);
    document.addEventListener("keydown", onKeydown);

    refresh();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})(window);
