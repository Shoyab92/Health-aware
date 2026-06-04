/**
 * Shared UI helpers used by every page.
 * - Mobile nav toggle
 * - Animated counters (data-counter="123")
 * - Reveal-on-scroll (data-reveal)
 * - Ripple position for .ha-btn
 * - Number / date formatters on HA.fmt
 */
(function () {
  window.HA = window.HA || {};

  const HA = window.HA;

  HA.fmt = {
    number(n) {
      if (n === null || n === undefined || isNaN(n)) return "0";
      const num = Number(n);
      if (num >= 1e6) return (num / 1e6).toFixed(1).replace(/\.0$/, "") + "M";
      if (num >= 1e3) return (num / 1e3).toFixed(1).replace(/\.0$/, "") + "k";
      return num.toLocaleString();
    },
    short(n) { return HA.fmt.number(n); },
    date(iso) {
      if (!iso) return "";
      const d = new Date(iso);
      if (isNaN(d.getTime())) return "";
      return d.toLocaleDateString(undefined, { day: "2-digit", month: "short", year: "numeric" });
    },
    relative(iso) {
      if (!iso) return "";
      const d = new Date(iso);
      const diff = (Date.now() - d.getTime()) / 1000;
      if (diff < 60) return "just now";
      if (diff < 3600) return Math.floor(diff / 60) + "m ago";
      if (diff < 86400) return Math.floor(diff / 3600) + "h ago";
      if (diff < 604800) return Math.floor(diff / 86400) + "d ago";
      return HA.fmt.date(iso);
    },
  };

  // --- Mobile nav toggle ---
  function bindNavToggle() {
    document.querySelectorAll("[data-nav-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const links = document.querySelector("[data-nav-links]");
        if (links) links.classList.toggle("is-open");
      });
    });
  }

  // --- Animated counters ---
  function animateCounter(el) {
    const target = Number(el.dataset.counter || el.textContent || 0);
    if (!isFinite(target)) return;
    const duration = Number(el.dataset.duration || 1100);
    const startTime = performance.now();
    const prefix = el.dataset.prefix || "";
    const suffix = el.dataset.suffix || "";
    const decimals = Number(el.dataset.decimals || 0);
    function tick(now) {
      const t = Math.min(1, (now - startTime) / duration);
      const eased = 1 - Math.pow(1 - t, 3);
      const value = target * eased;
      el.textContent = prefix + (decimals ? value.toFixed(decimals) : Math.round(value).toLocaleString()) + suffix;
      if (t < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  }
  function startCounters() {
    const elements = document.querySelectorAll("[data-counter]");
    if (!elements.length) return;
    if (!("IntersectionObserver" in window)) {
      elements.forEach(animateCounter);
      return;
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          animateCounter(e.target);
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.4 });
    elements.forEach((el) => io.observe(el));
  }

  // --- Reveal-on-scroll ---
  function startReveal() {
    const els = document.querySelectorAll("[data-reveal]");
    if (!els.length) return;
    if (!("IntersectionObserver" in window)) {
      els.forEach((el) => el.classList.add("ha-fade-up"));
      return;
    }
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add("ha-fade-up");
          io.unobserve(e.target);
        }
      });
    }, { threshold: 0.15 });
    els.forEach((el) => io.observe(el));
  }

  // --- Button ripple position ---
  function bindRipples() {
    document.addEventListener("pointermove", (e) => {
      const btn = e.target.closest && e.target.closest(".ha-btn");
      if (!btn) return;
      const r = btn.getBoundingClientRect();
      btn.style.setProperty("--rx", ((e.clientX - r.left) / r.width * 100) + "%");
      btn.style.setProperty("--ry", ((e.clientY - r.top) / r.height * 100) + "%");
    });
  }

  document.addEventListener("DOMContentLoaded", () => {
    bindNavToggle();
    startCounters();
    startReveal();
    bindRipples();
  });
})();
