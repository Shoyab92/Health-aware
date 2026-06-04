/**
 * HealthAware toast notification helper.
 * Usage:
 *   HA.toast.success("Saved");
 *   HA.toast.error("Something went wrong");
 *   HA.toast.info("Heads up");
 *   HA.toast.warning("Careful");
 */
(function () {
  const ICON = { success: "✅", error: "⚠️", info: "💡", warning: "⚡" };
  const DEFAULT_DURATION = 3500;

  function ensureRoot() {
    let root = document.getElementById("ha-toasts");
    if (!root) {
      root = document.createElement("div");
      root.id = "ha-toasts";
      root.setAttribute("role", "status");
      root.setAttribute("aria-live", "polite");
      document.body.appendChild(root);
    }
    return root;
  }

  function show(message, kind = "info", duration = DEFAULT_DURATION) {
    if (!message) return;
    const root = ensureRoot();
    const el = document.createElement("div");
    el.className = `ha-toast ${kind}`;
    el.innerHTML = `
      <span class="ha-toast-icon">${ICON[kind] || ICON.info}</span>
      <span class="ha-toast-msg"></span>
    `;
    el.querySelector(".ha-toast-msg").textContent = String(message);
    root.appendChild(el);
    requestAnimationFrame(() => el.classList.add("show"));

    const remove = () => {
      el.classList.remove("show");
      setTimeout(() => el.remove(), 280);
    };
    el.addEventListener("click", remove);
    if (duration > 0) setTimeout(remove, duration);
  }

  window.HA = window.HA || {};
  window.HA.toast = {
    show,
    success: (m, d) => show(m, "success", d),
    error: (m, d) => show(m, "error", d),
    info: (m, d) => show(m, "info", d),
    warning: (m, d) => show(m, "warning", d),
  };
})();
