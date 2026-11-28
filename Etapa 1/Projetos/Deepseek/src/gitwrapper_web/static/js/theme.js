(function (global) {
  "use strict";

  var STORAGE_KEY = "gitwrapper.theme";
  var current = "dark";

  function icon(theme) {
    return theme === "dark" ? "☀" : "☾";
  }

  function labelKey(theme) {
    return theme === "dark" ? "nav.theme.toLight" : "nav.theme.toDark";
  }

  function apply(theme) {
    current = theme === "light" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", current);
    var button = document.getElementById("theme-toggle");
    if (button) {
      button.textContent = icon(current);
      var key = labelKey(current);
      button.setAttribute("data-i18n-aria-label", key);
      button.setAttribute("data-i18n-title", key);
      if (global.GitWrapperI18n) {
        button.setAttribute("aria-label", global.GitWrapperI18n.t(key));
        button.setAttribute("title", global.GitWrapperI18n.t(key));
      }
    }
    return current;
  }

  function toggle() {
    var next = current === "dark" ? "light" : "dark";
    apply(next);
    try {
      sessionStorage.setItem(STORAGE_KEY, next);
    } catch (error) {
      /* sessionStorage indisponível */
    }
    return next;
  }

  function restore() {
    var stored = null;
    try {
      stored = sessionStorage.getItem(STORAGE_KEY);
    } catch (error) {
      stored = null;
    }
    return apply(stored === "light" ? "light" : "dark");
  }

  function getTheme() {
    return current;
  }

  global.GitWrapperTheme = {
    apply: apply,
    toggle: toggle,
    restore: restore,
    getTheme: getTheme,
    storageKey: STORAGE_KEY
  };
})(window);
