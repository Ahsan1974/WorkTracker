(function () {
  const root = document.documentElement;
  const storedTheme = localStorage.getItem("workhub-theme") || "system";

  function systemTheme() {
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function applyTheme(mode) {
    const resolved = mode === "system" ? systemTheme() : mode;
    root.setAttribute("data-theme", resolved);
    localStorage.setItem("workhub-theme", mode);
    document.querySelectorAll("[data-theme-option]").forEach((el) => {
      el.classList.toggle("active", el.getAttribute("data-theme-option") === mode);
    });
  }

  applyTheme(storedTheme);
  window.matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if ((localStorage.getItem("workhub-theme") || "system") === "system") applyTheme("system");
  });

  document.addEventListener("click", (event) => {
    const option = event.target.closest("[data-theme-option]");
    if (option) applyTheme(option.getAttribute("data-theme-option"));
  });

  const collapsed = localStorage.getItem("workhub-sidebar") === "collapsed";
  if (collapsed) document.body.classList.add("sidebar-collapsed");

  const toggle = document.getElementById("sidebar-toggle");
  if (toggle) {
    toggle.addEventListener("click", () => {
      if (window.innerWidth < 992) {
        document.querySelector(".sidebar")?.classList.toggle("open");
        return;
      }
      document.body.classList.toggle("sidebar-collapsed");
      localStorage.setItem(
        "workhub-sidebar",
        document.body.classList.contains("sidebar-collapsed") ? "collapsed" : "expanded"
      );
    });
  }

  if (window.lucide) window.lucide.createIcons();

  document.querySelectorAll(".copy-cmd").forEach((button) => {
    button.addEventListener("click", async (event) => {
      event.preventDefault();
      event.stopPropagation();
      const pre = button.closest(".command-card")?.querySelector("pre");
      const text = button.getAttribute("data-command") || pre?.textContent || "";
      try {
        await navigator.clipboard.writeText(text);
        const original = button.textContent;
        button.textContent = "Copied!";
        showToast("Command copied.");
        setTimeout(() => {
          button.textContent = original;
        }, 1400);
      } catch (err) {
        showToast("Could not copy command.");
      }
    });
  });

  function showToast(message) {
    const container = document.querySelector(".toast-container");
    if (!container || !window.bootstrap) return;
    const el = document.createElement("div");
    el.className = "toast align-items-center border-0 show";
    el.setAttribute("role", "alert");
    el.innerHTML = `<div class="d-flex"><div class="toast-body">${message}</div>
      <button type="button" class="btn-close me-2 m-auto" data-bs-dismiss="toast"></button></div>`;
    container.appendChild(el);
    bootstrap.Toast.getOrCreateInstance(el, { delay: 2800 }).show();
  }

  document.querySelectorAll(".django-toast").forEach((el) => {
    if (window.bootstrap) bootstrap.Toast.getOrCreateInstance(el, { delay: 3200 }).show();
  });

  const searchInput = document.getElementById("global-search");
  document.addEventListener("keydown", (event) => {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === "k") {
      event.preventDefault();
      searchInput?.focus();
      searchInput?.select();
    }
  });

  let pending = null;
  document.addEventListener("keydown", (event) => {
    const tag = event.target.tagName;
    if (["INPUT", "TEXTAREA", "SELECT"].includes(tag) || event.target.isContentEditable) return;
    const key = event.key.toLowerCase();
    if (pending === "n") {
      const map = { t: "/tickets/new/", c: "/change-requests/new/", p: "/projects/new/" };
      if (map[key]) window.location.href = map[key];
      pending = null;
      return;
    }
    if (key === "n" && !event.ctrlKey && !event.metaKey) {
      pending = "n";
      setTimeout(() => {
        pending = null;
      }, 900);
    }
  });

  document.querySelectorAll("tr[data-href]").forEach((row) => {
    row.addEventListener("click", (event) => {
      if (event.target.closest("a, button, form")) return;
      window.location.href = row.getAttribute("data-href");
    });
  });

  function csrfToken() {
    const match = document.cookie.match(/csrftoken=([^;]+)/);
    return match ? decodeURIComponent(match[1]) : "";
  }

  async function requestNotifications() {
    if (!("Notification" in window)) {
      showToast("This browser does not support notifications.");
      return false;
    }
    if (Notification.permission === "granted") return true;
    const result = await Notification.requestPermission();
    if (result === "granted") {
      showToast("Notifications enabled. Keep workhub open for reminders.");
      return true;
    }
    showToast("Notifications were blocked. Enable them in the browser settings.");
    return false;
  }

  document.getElementById("enable-notifications")?.addEventListener("click", (event) => {
    event.preventDefault();
    requestNotifications();
  });

  const firedKey = "workhub-fired-alerts";
  function firedMap() {
    try {
      return JSON.parse(localStorage.getItem(firedKey) || "{}");
    } catch (err) {
      return {};
    }
  }

  async function pollAlerts() {
    try {
      const response = await fetch("/alerts/upcoming.json", { credentials: "same-origin" });
      if (!response.ok) return;
      const payload = await response.json();
      const now = Date.now();
      const fired = firedMap();
      (payload.reminders || []).forEach((item) => {
        const notifyAt = new Date(item.notify_at).getTime();
        const remindAt = new Date(item.remind_at).getTime();
        if (now < notifyAt || now > remindAt + 2 * 60 * 1000 || fired[item.id]) return;
        fired[item.id] = true;
        localStorage.setItem(firedKey, JSON.stringify(fired));
        const body = item.notes || `Starts at ${new Date(item.remind_at).toLocaleString()}`;
        showToast(`${item.title} — ${item.notify_minutes_before} min`);
        if ("Notification" in window && Notification.permission === "granted") {
          const note = new Notification(item.title, { body, icon: "/static/img/favicon.png" });
          note.onclick = () => {
            window.focus();
            window.location.href = item.url || "/alerts/";
          };
        }
        fetch(`/alerts/${item.id}/notified/`, {
          method: "POST",
          credentials: "same-origin",
          headers: { "X-CSRFToken": csrfToken() },
        });
      });
    } catch (err) {
      /* ignore network blips */
    }
  }

  pollAlerts();
  setInterval(pollAlerts, 30000);

  document.querySelectorAll(".toggle-secret").forEach((button) => {
    button.addEventListener("click", () => {
      const cell = button.closest("td");
      const mask = cell?.querySelector(".secret-mask");
      if (!mask) return;
      const shown = button.getAttribute("data-open") === "1";
      if (shown) {
        mask.textContent = "••••••••";
        button.textContent = "Show";
        button.setAttribute("data-open", "0");
      } else {
        mask.textContent = button.getAttribute("data-secret") || "";
        button.textContent = "Hide";
        button.setAttribute("data-open", "1");
      }
    });
  });

  document.querySelectorAll(".copy-secret").forEach((button) => {
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(button.getAttribute("data-copy") || "");
        const original = button.textContent;
        button.textContent = "Copied";
        showToast("Copied.");
        setTimeout(() => {
          button.textContent = original;
        }, 1200);
      } catch (err) {
        showToast("Could not copy.");
      }
    });
  });

  document.querySelectorAll("[data-repeat]").forEach((group) => {
    group.addEventListener("click", (event) => {
      const add = event.target.closest(".repeat-add");
      const remove = event.target.closest(".repeat-remove");
      if (add) {
        const row = add.closest(".repeat-row");
        const clone = row.cloneNode(true);
        const input = clone.querySelector("input");
        if (input) input.value = "";
        row.after(clone);
        clone.querySelector("input")?.focus();
      }
      if (remove) {
        const rows = group.querySelectorAll(".repeat-row");
        if (rows.length < 2) return;
        remove.closest(".repeat-row")?.remove();
      }
    });
  });
})();
