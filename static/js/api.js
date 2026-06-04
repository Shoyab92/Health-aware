/**
 * Thin fetch wrapper that:
 *  - sends JSON
 *  - automatically attaches Authorization: Bearer <jwt> when present
 *  - throws a typed Error with .status, .message, .errors on non-2xx
 *  - on 401, clears local auth and redirects to /login
 */
(function () {
  const TOKEN_KEY = "ha_token";
  const USER_KEY = "ha_user";

  function getToken() {
    return localStorage.getItem(TOKEN_KEY) || "";
  }
  function setToken(token) {
    if (token) localStorage.setItem(TOKEN_KEY, token);
    else localStorage.removeItem(TOKEN_KEY);
  }
  function getUser() {
    try {
      return JSON.parse(localStorage.getItem(USER_KEY) || "null");
    } catch (_) {
      return null;
    }
  }
  function setUser(user) {
    if (user) localStorage.setItem(USER_KEY, JSON.stringify(user));
    else localStorage.removeItem(USER_KEY);
  }
  function clearAuth() {
    setToken(null);
    setUser(null);
  }

  class ApiError extends Error {
    constructor(message, status, errors) {
      super(message);
      this.status = status;
      this.errors = errors || null;
    }
  }

  async function request(path, { method = "GET", body, headers = {}, raw = false } = {}) {
    const finalHeaders = {
      Accept: "application/json",
      ...headers,
    };
    let payload = body;
    if (body && typeof body === "object" && !(body instanceof FormData)) {
      finalHeaders["Content-Type"] = "application/json";
      payload = JSON.stringify(body);
    }
    const token = getToken();
    if (token) finalHeaders["Authorization"] = `Bearer ${token}`;

    const res = await fetch(path, {
      method,
      headers: finalHeaders,
      body: payload,
      credentials: "same-origin",
    });

    if (raw) return res;

    let data = null;
    const ct = res.headers.get("content-type") || "";
    if (ct.includes("application/json")) {
      try {
        data = await res.json();
      } catch (_) {
        data = null;
      }
    } else {
      data = { message: await res.text() };
    }

    if (!res.ok) {
      if (res.status === 401) {
        clearAuth();
        if (!location.pathname.startsWith("/login")) {
          location.href = "/login";
        }
      }
      const message = (data && data.message) || `Request failed (${res.status})`;
      throw new ApiError(message, res.status, data && data.errors);
    }
    return data;
  }

  window.HA = window.HA || {};
  window.HA.api = {
    request,
    get: (p, opts) => request(p, { ...opts, method: "GET" }),
    post: (p, body, opts) => request(p, { ...opts, method: "POST", body }),
    put: (p, body, opts) => request(p, { ...opts, method: "PUT", body }),
    del: (p, opts) => request(p, { ...opts, method: "DELETE" }),
    raw: (p, opts) => request(p, { ...opts, raw: true }),
    ApiError,
  };
  window.HA.auth = {
    getToken,
    setToken,
    getUser,
    setUser,
    clear: clearAuth,
    isLoggedIn: () => !!getToken() || !!getUser(),
    isAdmin: () => {
      const u = getUser();
      return !!u && u.role === "admin";
    },
  };
})();
