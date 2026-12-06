#!/usr/bin/env python3
"""Patch 3: inject the checkout auth bar into the VISIBLE modal panel.

The [aria-label] checkout element is a full-screen wrapper:
  wrapper > (old bar) + backdrop(absolute inset-0) + panel(relative z-10)
Inserting at wrapper top put the bar behind the backdrop. This patch targets
the panel (child with relative+z-10), inserts the bar after the subtitle,
and re-attaches it if React re-renders the panel content.
"""
import json
from pathlib import Path

WORKER = Path('/home/z/my-project/pbwork/worker.final.js')
src = WORKER.read_text()

NEW_CHIP = '''<div id="pb-auth-chip" style="position:fixed;right:18px;bottom:18px;z-index:2147483000;"><a id="pb-auth-chip-link" href="/login" style="display:inline-block;background:#101c3f;color:#ffffff;border:1px solid #2c3f77;border-radius:999px;padding:10px 18px;font:600 14px/1 Inter,system-ui,-apple-system,sans-serif;text-decoration:none;box-shadow:0 6px 24px rgba(0,0,0,0.45);">Sign in</a></div>
<script>
(function () {
  var link = document.getElementById("pb-auth-chip-link");
  function escHtml(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function setNativeValue(el, value) {
    var desc = Object.getOwnPropertyDescriptor(el, "value") || Object.getOwnPropertyDescriptor(Object.getPrototypeOf(el), "value");
    if (desc && desc.set) desc.set.call(el, value); else el.value = value;
    el.dispatchEvent(new Event("input", { bubbles: true }));
  }
  var SEL = '[aria-label="Playbeat Digital Secure Checkout"]';
  function prefill(u) {
    if (!u || !u.email) return;
    var em = document.querySelector(SEL + ' input[type="email"]') || document.querySelector(SEL + ' input[autocomplete="email"]');
    if (em && !em.value) setNativeValue(em, u.email);
    var tel = document.querySelector(SEL + ' input[type="tel"]');
    if (tel && !tel.value && u.phoneNumber) setNativeValue(tel, u.phoneNumber);
  }
  fetch("/api/auth/me").then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (j && j.ok && j.user) {
      var u = j.user;
      window.PB_AUTH = { user: u };
      if (link) {
        link.textContent = u.displayName || u.email || u.phoneNumber || "Account";
        link.setAttribute("href", "/account");
      }
      prefill(u);
    }
  }).catch(function () {});
  function findPanel(modal) {
    for (var i = 0; i < modal.children.length; i++) {
      var cls = String(modal.children[i].className || "");
      if (cls.indexOf("relative") >= 0 && cls.indexOf("z-10") >= 0) return modal.children[i];
    }
    return null;
  }
  function enhanceModal() {
    var modal = document.querySelector(SEL);
    if (!modal) return;
    var u = window.PB_AUTH && window.PB_AUTH.user;
    if (u) prefill(u);
    var panel = findPanel(modal);
    if (!panel) return;
    if (panel.querySelector("#pb-checkout-auth-bar")) return;
    var bar = document.createElement("div");
    bar.id = "pb-checkout-auth-bar";
    bar.style.cssText = "margin:10px 0 2px;padding:10px 14px;border-radius:10px;border:1px solid #2c3f77;background:#050d24;color:#c6cede;font:13px/1.5 Inter,system-ui,-apple-system,sans-serif;";
    if (u) {
      bar.innerHTML = '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;"><span>Signed in as <b style="color:#ffffff">' + escHtml(u.displayName || u.email || u.phoneNumber || "account") + '</b> - your orders and keys are saved to this account.</span><a href="/account" style="color:#8fa8ff;text-decoration:none;white-space:nowrap;">Manage account</a></div>';
    } else {
      bar.innerHTML = '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;"><span>Create an account so your orders and license keys stay in one place.</span><a href="/login?next=%2F" style="background:#7f9bff;color:#030a1f;border-radius:8px;padding:8px 14px;font-weight:600;text-decoration:none;white-space:nowrap;">Sign up / Sign in</a></div>';
    }
    var h2 = panel.querySelector("h2");
    var p = panel.querySelector("p");
    if (p && h2) p.insertAdjacentElement("afterend", bar);
    else if (h2) h2.insertAdjacentElement("afterend", bar);
    else panel.insertBefore(bar, panel.firstChild);
  }
  setInterval(enhanceModal, 800);
})();
</script>'''

start = src.index('var SIGNIN_CHIP_HTML = "')
term = src.index('";\n', start)
src = src[:start] + 'var SIGNIN_CHIP_HTML = ' + json.dumps(NEW_CHIP) + ';' + src[term + 2:]

WORKER.write_text(src)
print('patch3 OK; new size:', len(src))
