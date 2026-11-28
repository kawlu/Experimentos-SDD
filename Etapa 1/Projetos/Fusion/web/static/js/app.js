(function () {
  "use strict";

  const state = {
    language: "pt-BR",
    theme: "dark",
    page: 1,
    category: "repositories",
    term: "",
    lastNavigableItem: 0,
    requestId: 0
  };

  let locales = {};
  const byId = (id) => document.getElementById(id);

  async function loadLocale() {
    const file = state.language === "en-US" ? "en-US.json" : "pt-BR.json";
    try {
      locales = await fetch(`/i18n/${file}`).then((response) => response.json());
    } catch (_) {
      locales = {};
    }
  }

  function text(key) {
    if (key === "validation") return locales.errors?.validation || "";
    const parts = key.split(".");
    let value = locales;
    for (const part of parts) value = value?.[part];
    return value || key;
  }

  function applyLocale() {
    document.documentElement.lang = state.language;
    document.querySelectorAll("[data-i18n]").forEach((node) => {
      const value = text(node.dataset.i18n);
      if (value) node.textContent = value;
    });
    document.querySelectorAll("[data-i18n-category]").forEach((node) => {
      node.textContent = locales.categories?.[node.dataset.i18nCategory] || node.textContent;
    });
    byId("term").placeholder = text("termPlaceholder");
  }

  function applyTheme() {
    document.documentElement.dataset.theme = state.theme;
    byId("theme-toggle").textContent = state.theme === "dark" ? "☀" : "☾";
    byId("theme-toggle").setAttribute("aria-label", state.language === "pt-BR" ? "Alternar tema" : "Toggle theme");
  }

  function showLoading() {
    byId("results").hidden = false;
    byId("result-list").replaceChildren();
    byId("result-state").textContent = text("loading");
  }

  function itemLabel(item) {
    return item.full_name || item.title || item.name || item.login || item.message || item.name_or_title || "";
  }

  function renderItems(items) {
    const list = byId("result-list");
    list.replaceChildren();
    items.slice(0, 5).forEach((item) => {
      const li = document.createElement("li");
      li.className = "result-item";
      const link = document.createElement("a");
      link.href = item.html_url || item.url || "#";
      link.target = "_blank";
      link.rel = "noopener";
      link.textContent = itemLabel(item);
      li.appendChild(link);
      const detail = item.description || item.path || item.message || item.repository_full_name || item.state || "";
      if (detail) {
        const p = document.createElement("p");
        p.textContent = detail;
        li.appendChild(p);
      }
      list.appendChild(li);
    });
  }

  function updatePagination() {
    byId("page-indicator").textContent = `${text("page")} ${state.page}`;
    byId("previous-page").disabled = state.page <= 1;
    byId("next-page").disabled =
      state.lastNavigableItem <= 0 || state.page * 5 >= state.lastNavigableItem;
  }

  async function search(page) {
    const term = byId("term").value.trim();
    if (!term) {
      byId("form-error").hidden = false;
      byId("form-error").textContent = text("errors.validation");
      return;
    }
    byId("form-error").hidden = true;
    state.term = term;
    state.category = byId("category").value;
    state.page = page;
    const requestId = ++state.requestId;
    showLoading();

    try {
      const response = await fetch("/api/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          term: state.term,
          category: state.category,
          page: state.page,
          per_page: 5
        })
      });
      const data = await response.json();
      if (requestId !== state.requestId) return;
      if (data.error) {
        byId("result-list").replaceChildren();
        byId("result-state").textContent = text(`errors.${data.error}`);
        byId("result-total").textContent = "";
        updatePagination();
        return;
      }
      state.lastNavigableItem = data.last_navigable_item || 0;
      byId("result-total").textContent = `${data.total_count} ${text("total")}`;
      if (!data.items || data.items.length === 0) {
        byId("result-list").replaceChildren();
        byId("result-state").textContent = text("empty");
      } else {
        byId("result-state").textContent = "";
        renderItems(data.items);
      }
      updatePagination();
    } catch (_) {
      if (requestId !== state.requestId) return;
      byId("result-state").textContent = text("errors.communication");
    }
  }

  function clearResults() {
    ++state.requestId;
    state.page = 1;
    state.lastNavigableItem = 0;
    byId("results").hidden = true;
    byId("result-list").replaceChildren();
    byId("result-state").textContent = "";
    updatePagination();
  }

  document.addEventListener("DOMContentLoaded", async () => {
    await loadLocale();
    applyLocale();
    applyTheme();
    byId("search-form").addEventListener("submit", (event) => {
      event.preventEventDefault?.();
      event.preventDefault();
      search(1);
    });
    byId("clear-button").addEventListener("click", clearResults);
    byId("previous-page").addEventListener("click", () => {
      if (state.page > 1) search(state.page - 1);
    });
    byId("next-page").addEventListener("click", () => {
      if (!byId("next-page").disabled) search(state.page + 1);
    });
    byId("language-select").addEventListener("change", async (event) => {
      state.language = event.target.value;
      await loadLocale();
      applyLocale();
      applyTheme();
    });
    byId("theme-toggle").addEventListener("click", () => {
      state.theme = state.theme === "dark" ? "light" : "dark";
      applyTheme();
    });
  });
})();
