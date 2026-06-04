/**
 * Drop-in client-side guard. The server already protects pages, but this
 * keeps the UI in sync (e.g. hides admin-only nav, fills greeting names).
 */
(function () {
  async function syncWithBackend() {
    try {
      const res = await window.HA.api.get("/api/auth/me");
      if (res && res.data && res.data.user) {
        window.HA.auth.setUser(res.data.user);
        return res.data.user;
      }
    } catch (_) {
      window.HA.auth.clear();
    }
    return null;
  }

  function applyGreeting(user) {
    if (!user) return;
    document.querySelectorAll("[data-user-name]").forEach((el) => {
      el.textContent = user.name || "Friend";
    });
    document.querySelectorAll("[data-user-email]").forEach((el) => {
      el.textContent = user.email || "";
    });
  }

  function applyRoleVisibility(user) {
    const isAdmin = !!user && user.role === "admin";
    document.querySelectorAll("[data-admin-only]").forEach((el) => {
      el.style.display = isAdmin ? "" : "none";
    });
  }

  document.addEventListener("DOMContentLoaded", async () => {
    let user = window.HA.auth.getUser();
    if (!user) user = await syncWithBackend();
    applyGreeting(user);
    applyRoleVisibility(user);

    document.querySelectorAll("[data-logout]").forEach((el) => {
      el.addEventListener("click", async (e) => {
        e.preventDefault();
        try {
          await window.HA.api.post("/api/auth/logout");
        } catch (_) {
          /* best-effort */
        }
        window.HA.auth.clear();
        location.href = "/login";
      });
    });
  });
})();
