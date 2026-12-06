/* PlayBeat Spike Admin — shared shell, auth and helpers */
(function () {
  "use strict";

  var TOKEN_KEY = "pb_admin_token";
  var EXP_KEY = "pb_admin_token_exp";

  function escHtml(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  var SpikeAuth = {
    token: function () { return localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY) || ""; },
    expiresAt: function () { return Number(localStorage.getItem(EXP_KEY) || sessionStorage.getItem(EXP_KEY) || 0); },
    save: function (token, expiresAtIso, remember) {
      var store = remember ? localStorage : sessionStorage;
      store.setItem(TOKEN_KEY, token);
      store.setItem(EXP_KEY, String(expiresAtIso ? new Date(expiresAtIso).getTime() : Date.now() + 6048e5));
      if (remember) { localStorage.setItem(EXP_KEY, String(expiresAtIso ? new Date(expiresAtIso).getTime() : Date.now() + 6048e5)); }
    },
    clear: function () {
      localStorage.removeItem(TOKEN_KEY); localStorage.removeItem(EXP_KEY);
      sessionStorage.removeItem(TOKEN_KEY); sessionStorage.removeItem(EXP_KEY);
    },
    valid: function () {
      var t = this.token();
      if (!t) return false;
      var exp = this.expiresAt();
      return !exp || exp > Date.now() + 30000;
    },
    require: function () {
      if (!this.valid()) {
        var next = location.pathname === "/" ? "/" : location.pathname;
        location.replace("/login?next=" + encodeURIComponent(next));
        return false;
      }
      return true;
    }
  };

  function spikeApi(path, opts) {
    opts = opts || {};
    var headers = Object.assign({ "Content-Type": "application/json" }, opts.headers || {});
    var token = SpikeAuth.token();
    if (token) headers["Authorization"] = "Bearer " + token;
    return fetch(path, {
      method: opts.method || "GET",
      headers: headers,
      body: opts.body ? JSON.stringify(opts.body) : undefined
    }).then(function (res) {
      if (res.status === 401) {
        SpikeAuth.clear();
        location.replace("/login?next=" + encodeURIComponent(location.pathname));
        throw new Error("Session expired — sign in again.");
      }
      return res.json().catch(function () { return {}; }).then(function (data) {
        if (!res.ok) {
          var message = (data && (data.error || data.message)) || ("Request failed (" + res.status + ")");
          var err = new Error(message);
          err.status = res.status;
          err.data = data;
          throw err;
        }
        return data;
      });
    });
  }

  /* ── formatting helpers ── */
  function money(value, currency) {
    try {
      return new Intl.NumberFormat("en-US", { style: "currency", currency: currency || "USD", maximumFractionDigits: 2 }).format(Number(value) || 0);
    } catch (e) { return "$" + (Number(value) || 0).toFixed(2); }
  }
  function compact(value) {
    return new Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 1 }).format(Number(value) || 0);
  }
  function timeAgo(iso) {
    var t = new Date(iso).getTime();
    if (!t || isNaN(t)) return "—";
    var diff = Date.now() - t;
    if (diff < 0) diff = 0;
    var mins = Math.floor(diff / 60000);
    if (mins < 1) return "just now";
    if (mins < 60) return mins + "m ago";
    var hrs = Math.floor(mins / 60);
    if (hrs < 24) return hrs + "h ago";
    var days = Math.floor(hrs / 24);
    if (days < 30) return days + "d ago";
    return new Date(t).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" });
  }
  function clockTime(iso) {
    var t = new Date(iso).getTime();
    if (!t || isNaN(t)) return "—";
    return new Date(t).toLocaleTimeString("en-US", { hour: "2-digit", minute: "2-digit", hour12: true });
  }
  function chipTone(status) {
    var s = String(status || "").toUpperCase();
    if (/COMPLETE|PAID|FULFILLED|APPROVED|DELIVERED|ACTIVE|WON|DONE|READY/.test(s)) return "green";
    if (/PENDING|VERIFICATION|REVIEW|PROCESSING|QUEUED|CONTACTED|NEW/.test(s)) return "amber";
    if (/FAIL|CANCEL|REFUND|REJECT|ERROR|EXPIRE|LOST/.test(s)) return "red";
    if (/MANUAL|BANK|TRANSFER/.test(s)) return "blue";
    return "grey";
  }
  var CHIP_TONES = chipTone;

  var AVATAR_GRADIENTS = [
    "linear-gradient(135deg,#5d87ff,#4a6cf7)",
    "linear-gradient(135deg,#13deb9,#0bb79a)",
    "linear-gradient(135deg,#ffae1f,#f7910c)",
    "linear-gradient(135deg,#763ebd,#5e32a8)",
    "linear-gradient(135deg,#fa896b,#f06445)"
  ];
  function avatarGradient(i) { return AVATAR_GRADIENTS[i % AVATAR_GRADIENTS.length]; }

  /* ── defensive field readers ── */
  function get(obj) {
    if (!obj || typeof obj !== "object") return undefined;
    var rec = obj;
    for (var i = 1; i < arguments.length; i++) {
      var v = rec[arguments[i]];
      if (v !== undefined && v !== null && v !== "") return v;
    }
    return undefined;
  }
  function num(v) {
    var n = typeof v === "number" ? v : parseFloat(String(v == null ? "" : v));
    return isFinite(n) ? n : 0;
  }
  function str(v, fallback) {
    return typeof v === "string" && v.trim() ? v : (fallback || "");
  }

  /* ── shell injection ── */
  var ICONS = {
    dashboard: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="14" y="12" width="7" height="9" rx="1"/><rect x="3" y="16" width="7" height="5" rx="1"/></svg>',
    orders: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="21" r="1"/><circle cx="20" cy="21" r="1"/><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"/></svg>',
    catalog: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 2 3 6v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2V6l-3-4Z"/><path d="M3 6h18"/><path d="M16 10a4 4 0 0 1-8 0"/></svg>',
    crm: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    analytics: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
    integrations: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22a10 10 0 1 1 10-10"/><path d="M22 12A10 10 0 0 1 12 22"/><circle cx="12" cy="12" r="3"/></svg>',
    store: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9 5 3h14l2 6"/><path d="M3 9h18v3a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0Z"/><path d="M5 12v9h14v-9"/></svg>',
    logout: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/></svg>',
    menu: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6h16M4 12h16M4 18h16"/></svg>',
    bell: '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9"/><path d="M10.3 21a1.94 1.94 0 0 0 3.4 0"/></svg>',
    search: '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>'
  };

  var NAV = [
    { group: "Home", items: [{ id: "dashboard", href: "/", label: "Dashboard", icon: "dashboard" }] },
    {
      group: "Management",
      items: [
        { id: "orders", href: "/orders", label: "Orders", icon: "orders", badge: "orders" },
        { id: "catalog", href: "/catalog", label: "Catalog", icon: "catalog", badge: "catalog" },
        { id: "crm", href: "/inquiries", label: "CRM", icon: "crm", badge: "crm" },
        { id: "analytics", href: "/analytics", label: "Analytics", icon: "analytics" },
        { id: "integrations", href: "/integrations", label: "Integrations", icon: "integrations" }
      ]
    }
  ];

  function initShell(opts) {
    opts = opts || {};
    var sidebarEl = document.querySelector(".spike-sidebar");
    var backdrop = document.querySelector(".spike-backdrop");
    var burger = document.querySelector(".spike-burger");
    if (sidebarEl) {
      var html = '';
      html += '<div class="spike-logo"><span class="spike-logo-mark"><svg width="18" height="18" viewBox="0 0 24 24" fill="#fff"><path d="M8 5.14v13.72c0 .8.87 1.3 1.56.88l11.2-6.86a1.03 1.03 0 0 0 0-1.76L9.56 4.26A1.03 1.03 0 0 0 8 5.14Z"/></svg></span>PlayBeat</div>';
      html += '<div class="spike-logo-sub">Admin Console</div>';
      for (var g = 0; g < NAV.length; g++) {
        var group = NAV[g];
        html += '<div class="spike-nav-label">' + escHtml(group.group) + '</div>';
        for (var i = 0; i < group.items.length; i++) {
          var item = group.items[i];
          var active = opts.active === item.id ? " active" : "";
          html += '<a class="spike-nav-item' + active + '" href="' + item.href + '" data-badge-for="' + (item.badge || "") + '">' +
            ICONS[item.icon] + " " + escHtml(item.label) +
            '<span class="spike-nav-badge" style="display:none" data-badge="' + (item.badge || "") + '">0</span></a>';
        }
      }
      html += '<div class="spike-nav-external"><a class="spike-nav-item" href="https://playbeat.digital/" target="_blank" rel="noopener">' + ICONS.store + ' Open storefront</a></div>';
      html += '<div style="margin-top:auto"><button type="button" class="spike-nav-item" id="spike-logout">' + ICONS.logout + ' Sign out</button></div>';
      sidebarEl.innerHTML = html;
      var logoutBtn = sidebarEl.querySelector("#spike-logout");
      if (logoutBtn) logoutBtn.addEventListener("click", function () {
        SpikeAuth.clear();
        location.replace("/login");
      });
      if (opts.badges) setBadges(opts.badges);
    }
    if (burger) burger.addEventListener("click", function () {
      if (sidebarEl) sidebarEl.classList.toggle("open");
      if (backdrop) backdrop.classList.toggle("show");
    });
    if (backdrop) backdrop.addEventListener("click", function () {
      if (sidebarEl) sidebarEl.classList.remove("open");
      backdrop.classList.remove("show");
    });
    var who = document.getElementById("spike-who");
    if (who) {
      who.innerHTML = "<b>Administrator</b><span>playbeat.digital</span>";
    }
    var search = document.getElementById("spike-search-input");
    if (search && typeof opts.onSearch === "function") {
      search.addEventListener("input", function () { opts.onSearch(search.value.trim().toLowerCase()); });
    }
  }

  function setBadges(badges) {
    document.querySelectorAll("[data-badge]").forEach(function (el) {
      var key = el.getAttribute("data-badge");
      var v = badges && badges[key] ? Number(badges[key]) : 0;
      if (v > 0) { el.textContent = v > 99 ? "99+" : String(v); el.style.display = ""; }
      else { el.style.display = "none"; }
    });
  }

  function loadIconsIntoHead() {
    var fav = document.createElement("link");
    fav.rel = "icon"; fav.type = "image/svg+xml"; fav.href = "/favicon.svg";
    document.head.appendChild(fav);
  }

  function pageHead(title, crumb) {
    return '<div class="spike-heading-row"><div><h1 class="spike-page-title">' + escHtml(title) + '</h1>' +
      '<p class="spike-breadcrumb">Home <span style="margin:0 4px">/</span> <b>' + escHtml(crumb || title) + '</b></p></div>' +
      '<div class="spike-toolbar" id="spike-page-actions"></div></div>';
  }

  function mountAlert(id) {
    var el = document.getElementById(id);
    if (!el) return null;
    return function (kind, msg) {
      if (!msg) { el.innerHTML = ""; el.style.display = "none"; return; }
      el.style.display = "";
      el.className = "spike-alert " + (kind || "info");
      el.textContent = msg;
    };
  }

  window.Spike = {
    escHtml: escHtml,
    auth: SpikeAuth,
    api: spikeApi,
    money: money,
    compact: compact,
    timeAgo: timeAgo,
    clockTime: clockTime,
    chipTone: CHIP_TONES,
    avatarGradient: avatarGradient,
    get: get,
    num: num,
    str: str,
    icons: ICONS,
    initShell: initShell,
    setBadges: setBadges,
    pageHead: pageHead,
    mountAlert: mountAlert
  };
  loadIconsIntoHead();
})();
