/* Shared theme contract. Generated copies: run node scripts/sync-web-assets.mjs. */
(() => {
  "use strict";
  const key = "istarcloud-theme";
  const root = document.documentElement;
  const selector = "#theme-btn, #theme-btn-bar, #theme-toggle, #themeBtn";
  const current = () => root.classList.contains("light") ? "light" : "dark";
  let changing = false;
  async function toggle(button) {
    if (changing) return;
    const next = current() === "light" ? "dark" : "light";
    if (!document.startViewTransition || matchMedia("(prefers-reduced-motion: reduce)").matches) {
      apply(next, true);
      return;
    }
    changing = true;
    const rect = button?.getBoundingClientRect();
    const x = rect ? rect.left + rect.width / 2 : innerWidth / 2;
    const y = rect ? rect.top + rect.height / 2 : innerHeight / 2;
    const radius = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    let transition;
    try {
      transition = document.startViewTransition(() => apply(next, true));
      await transition.ready;
      await root.animate({ clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${radius}px at ${x}px ${y}px)`] }, {
        duration: 480, easing: "cubic-bezier(.22,.8,.26,.99)", pseudoElement: "::view-transition-new(root)",
      }).finished;
    } catch {
      transition?.skipTransition();
      apply(next, true);
    } finally {
      if (transition) await transition.finished.catch(() => {});
      changing = false;
    }
  }
  function apply(theme, persist = false) {
    const light = theme !== "dark";
    root.classList.toggle("light", light);
    const metas = [...document.querySelectorAll('meta[name="theme-color"]')];
    const meta = metas.shift();
    if (meta) {
      meta.removeAttribute("media");
      meta.content = light ? "#f2f0f5" : "#171821";
    }
    metas.forEach(item => item.remove());
    document.querySelectorAll(selector).forEach(button => {
      button.setAttribute("aria-label", light ? "Cambiar a tema oscuro" : "Cambiar a tema claro");
      button.title = button.getAttribute("aria-label");
    });
    if (persist) try { localStorage.setItem(key, current()); } catch { /* private browsing */ }
    dispatchEvent(new CustomEvent("istar:theme", { detail: current() }));
  }
  let saved;
  try { saved = localStorage.getItem(key); } catch { /* light is the product default */ }
  apply(saved);
  document.addEventListener("DOMContentLoaded", () => apply(current()), { once: true });
  document.addEventListener("click", event => {
    const button = event.target.closest(selector);
    if (button) void toggle(button);
  });
  addEventListener("storage", event => { if (event.key === key) apply(event.newValue); });
  window.IstarTheme = Object.freeze({ current, apply, toggle });
})();
