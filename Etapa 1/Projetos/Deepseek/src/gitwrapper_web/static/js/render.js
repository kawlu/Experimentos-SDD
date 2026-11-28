(function (global) {
  "use strict";

  var ERROR_KEYS = {
    validation_error: "error.validation",
    search_syntax_error: "error.syntax",
    authentication_required: "error.auth",
    invalid_credentials: "error.invalidCredentials",
    permission_denied: "error.permission",
    rate_limit_exceeded: "error.rateLimit",
    not_found: "error.notFound",
    service_unavailable: "error.unavailable",
    communication_error: "error.communication",
    timeout: "error.timeout",
    invalid_response: "error.invalidResponse",
    invalid_parameter: "error.invalidParameter",
    invalid_resource: "error.invalidResource"
  };

  function t(key, params) {
    return global.GitWrapperI18n ? global.GitWrapperI18n.t(key, params) : key;
  }

  function el(tag, className, text) {
    var node = document.createElement(tag);
    if (className) {
      node.className = className;
    }
    if (text !== undefined && text !== null) {
      node.textContent = text;
    }
    return node;
  }

  function renderAvatar(item) {
    if (item.avatar_url) {
      var img = document.createElement("img");
      img.className = "avatar";
      img.src = item.avatar_url;
      img.alt = item.title;
      img.loading = "lazy";
      return img;
    }
    var fallback = el("span", "avatar-fallback", t("results.avatarFallback"));
    fallback.setAttribute("aria-hidden", "true");
    return fallback;
  }

  function renderItem(item) {
    var li = el("li", "result-item");

    var title = el("a", "result-title");
    title.href = item.url;
    title.target = "_blank";
    title.rel = "noopener noreferrer";
    if (item.kind === "users") {
      title.appendChild(renderAvatar(item));
    }
    title.appendChild(el("span", null, item.title));
    li.appendChild(title);

    if (item.subtitle) {
      li.appendChild(el("p", "result-subtitle", item.subtitle));
    }
    if (item.description) {
      li.appendChild(el("p", "result-description", item.description));
    }

    var meta = [];
    if (item.state) {
      var stateKey = "results.state." + item.state;
      meta.push(t(stateKey));
    }
    (item.meta || []).forEach(function (entry) {
      meta.push(entry);
    });
    if (meta.length > 0) {
      var list = el("ul", "result-meta");
      meta.forEach(function (entry) {
        list.appendChild(el("li", null, entry));
      });
      li.appendChild(list);
    }

    return li;
  }

  function renderResults(state) {
    var container = document.getElementById("results");
    var list = document.getElementById("results-list");
    var total = document.getElementById("results-total");
    var partial = document.getElementById("partial-warning");
    var loading = document.getElementById("loading-indicator");
    var error = document.getElementById("error-message");
    var pagination = document.getElementById("pagination");

    if (state.status === "idle") {
      container.hidden = true;
      return;
    }

    container.hidden = false;
    list.innerHTML = "";
    error.hidden = true;
    error.textContent = "";
    loading.hidden = state.status !== "loading";
    partial.hidden = !state.incomplete;

    if (state.total !== null) {
      total.textContent = t("results.total", { total: state.total });
    } else {
      total.textContent = "";
    }

    if (state.status === "error") {
      var key = ERROR_KEYS[state.errorCode] || "error.communication";
      error.textContent = t(key);
      error.hidden = false;
      pagination.hidden = true;
      return;
    }

    if (state.status === "empty") {
      list.appendChild(el("li", "empty-state", t("results.empty")));
      pagination.hidden = true;
      return;
    }

    state.items.forEach(function (item) {
      list.appendChild(renderItem(item));
    });

    renderPagination(state);
  }

  function renderPagination(state) {
    var pagination = document.getElementById("pagination");
    var prev = document.getElementById("prev-page");
    var next = document.getElementById("next-page");
    var indicator = document.getElementById("page-indicator");

    if (state.totalPages === 0) {
      pagination.hidden = true;
      return;
    }

    pagination.hidden = false;
    prev.disabled = state.page <= 1;
    next.disabled = state.page >= state.totalPages;
    indicator.textContent = t("pagination.pageOf", {
      page: state.page,
      totalPages: state.totalPages
    });
  }

  global.GitWrapperRender = {
    renderResults: renderResults,
    renderPagination: renderPagination,
    errorKeys: ERROR_KEYS
  };
})(window);
