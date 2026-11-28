(function (global) {
  "use strict";

  var controller = null;

  function abort() {
    if (controller) {
      controller.abort();
      controller = null;
    }
  }

  function search(params) {
    abort();
    controller = new AbortController();
    var query = new URLSearchParams({
      q: params.term,
      type: params.resource,
      page: String(params.page)
    });
    if (params.sort) {
      query.set("sort", params.sort);
    }
    if (params.order) {
      query.set("order", params.order);
    }

    return fetch("/api/search?" + query.toString(), {
      method: "GET",
      headers: { Accept: "application/json" },
      signal: controller.signal
    }).then(function (response) {
      return response.json().then(function (body) {
        return { ok: response.ok, status: response.status, body: body };
      });
    });
  }

  global.GitWrapperApi = {
    search: search,
    abort: abort
  };
})(window);
