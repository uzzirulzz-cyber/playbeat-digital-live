#!/usr/bin/env python3
"""Patch worker.final.js with customer account area + checkout auth bridge:

- GET  /account                       worker-rendered SaaS-style account settings
                                      (profile / notifications / security / orders)
- GET  /api/account/profile           session user + KV profile merged
- POST /api/account/profile           save displayName / phone (KV, per uid)
- POST /api/account/notifications     save prefs (orderUpdates, productNews, securityAlerts)
- GET  /api/account/sessions          active sessions of this uid (masked, current flagged)
- POST /api/account/sessions/revoke-others
- GET  /api/account/orders            orders matching uid or account email
- POST /api/orders/manual             enriched: signed-in session attaches customerUid/email
- GET  /api/auth/me                   now merged with KV profile (displayName/phone/prefs)
- Sign-in chip upgraded               chip -> /account when signed in; checkout modal gets
                                      "Sign up / Sign in" bar + email prefill (window.PB_AUTH)
- /login                              honors ?next= redirect after verify; account link

Idempotent: skips if ACCOUNT_PAGE_TEMPLATE already present. Never prints secrets.
"""
import json
from pathlib import Path

WORKER = Path('/home/z/my-project/pbwork/worker.final.js')
PAGE = Path('/home/z/my-project/scripts/account_page.html')
src = WORKER.read_text()

if 'ACCOUNT_PAGE_TEMPLATE' in src:
    print('already patched - nothing to do')
    raise SystemExit(0)

ACCOUNT_PAGE = PAGE.read_text()


def must_replace(text, anchor, new, label):
    count = text.count(anchor)
    assert count == 1, f'{label}: anchor found {count} times (need exactly 1)'
    return text.replace(anchor, new)


def esc_for_template(js_text):
    """Escape a JS snippet for embedding inside a JSON-stringified template."""
    return json.dumps(js_text)[1:-1]


# ------------------------------------------------------------------ P1 helpers
HELPERS_JS = '''var PROFILE_KV_PREFIX = "pb:auth:p:";
var ACCOUNT_PAGE_TEMPLATE = {ACCOUNT};
function defaultPrefs() { return { orderUpdates: true, productNews: false, securityAlerts: true }; }
__name(defaultPrefs, "defaultPrefs");
async function loadProfileDoc(env, uid) {
  try {
    const raw = await env.PLAYBEAT_KV.get(PROFILE_KV_PREFIX + uid);
    if (raw) {
      const d = JSON.parse(raw);
      return { displayName: d.displayName || "", phone: d.phone || "", prefs: Object.assign(defaultPrefs(), d.prefs || {}), updatedAt: d.updatedAt || "" };
    }
  } catch {
  }
  return { displayName: "", phone: "", prefs: defaultPrefs(), updatedAt: "" };
}
__name(loadProfileDoc, "loadProfileDoc");
async function saveProfileDoc(env, uid, patch) {
  const cur = await loadProfileDoc(env, uid);
  const next = Object.assign({}, cur, patch);
  next.prefs = Object.assign(defaultPrefs(), patch && patch.prefs ? patch.prefs : cur.prefs);
  next.updatedAt = new Date().toISOString();
  await env.PLAYBEAT_KV.put(PROFILE_KV_PREFIX + uid, JSON.stringify(next));
  return next;
}
__name(saveProfileDoc, "saveProfileDoc");
async function mergeProfileIntoUser(env, user) {
  if (!user || !user.uid) return user;
  const p = await loadProfileDoc(env, user.uid);
  const merged = Object.assign({}, user);
  if (p.displayName) merged.displayName = p.displayName;
  if (p.phone) merged.phone = p.phone;
  merged.prefs = p.prefs;
  return merged;
}
__name(mergeProfileIntoUser, "mergeProfileIntoUser");
function publicUserFields(u) {
  return {
    uid: u.uid || "", email: u.email || "", displayName: u.displayName || "",
    photoUrl: u.photoUrl || "", phoneNumber: u.phoneNumber || "", phone: u.phone || "",
    provider: u.provider || "", emailVerified: !!u.emailVerified,
    prefs: u.prefs || defaultPrefs()
  };
}
__name(publicUserFields, "publicUserFields");
function orderForCustomer(o) {
  return { orderId: o.orderId, createdAt: o.createdAt, updatedAt: o.updatedAt, status: o.status, statusDetail: o.statusDetail, paymentRail: o.paymentRail, manualChannel: o.manualChannel, currency: o.currency, totalUsd: o.totalUsd, totalPkr: o.totalPkr, items: o.items || [], issuedKeys: o.issuedKeys || [] };
}
__name(orderForCustomer, "orderForCustomer");
async function accountOrdersFor(env, user) {
  const data = await loadOrdersData(env);
  const email = String(user.email || "").toLowerCase();
  const uid = String(user.uid || "");
  return data.orders.filter((o) => (uid && o.customerUid === uid) || (email && String(o.customerEmail || "").toLowerCase() === email)).map(orderForCustomer);
}
__name(accountOrdersFor, "accountOrdersFor");
async function accountSessionsFor(env, user, currentToken) {
  const out = [];
  try {
    let done = false;
    let cursor;
    while (!done) {
      const it = await env.PLAYBEAT_KV.list({ prefix: AUTH_KV_PREFIX, cursor });
      for (const k of it.keys) {
        try {
          const raw = await env.PLAYBEAT_KV.get(k.name);
          if (!raw) continue;
          const rec = JSON.parse(raw);
          const u = rec.user || {};
          if (user.uid && u.uid !== user.uid) continue;
          out.push({
            tokenSuffix: k.name.slice(-6),
            createdAt: rec.createdAt || "",
            current: currentToken ? k.name === AUTH_KV_PREFIX + currentToken : false,
            userLabel: u.email || u.phoneNumber || u.displayName || ""
          });
        } catch {
        }
      }
      done = it.list_complete;
      cursor = it.cursor;
    }
  } catch {
  }
  return out;
}
__name(accountSessionsFor, "accountSessionsFor");
async function accountPageResponse(env, request) {
  const session = await getAuthSession(env, request);
  if (!session) {
    return new Response(null, { status: 302, headers: { Location: "/login?next=%2Faccount" } });
  }
  const user = await mergeProfileIntoUser(env, session.user);
  const withSince = Object.assign(publicUserFields(user), { since: session.createdAt || "" });
  const html = ACCOUNT_PAGE_TEMPLATE.replace("__ACCOUNT_USER__", () => JSON.stringify(withSince));
  return new Response(html, {
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" }
  });
}
__name(accountPageResponse, "accountPageResponse");
'''
helpers_block = HELPERS_JS.replace('{ACCOUNT}', json.dumps(ACCOUNT_PAGE))
src = must_replace(src, 'var LOGIN_PAGE_TEMPLATE = ', helpers_block + '\nvar LOGIN_PAGE_TEMPLATE = ', 'P1 helpers')

# ------------------------------------------------------------------ P2 account API routes
ACCOUNT_ROUTES_JS = '''      if (path === "/api/account/profile" && method === "GET") {
        const session = await getAuthSession(env, request);
        if (!session) return json({ ok: false, error: "Not signed in.", code: "NO_SESSION" }, 401);
        const merged = await mergeProfileIntoUser(env, session.user);
        return authJson({ ok: true, user: publicUserFields(merged), createdAt: session.createdAt });
      }
      if (path === "/api/account/profile" && method === "POST") {
        const session = await getAuthSession(env, request);
        if (!session) return json({ ok: false, error: "Not signed in.", code: "NO_SESSION" }, 401);
        const body = await readBody(request);
        const patch = {};
        if (typeof body.displayName === "string") patch.displayName = body.displayName.trim().slice(0, 80);
        if (typeof body.phone === "string") patch.phone = body.phone.trim().slice(0, 24);
        await saveProfileDoc(env, session.user.uid, patch);
        const merged = await mergeProfileIntoUser(env, session.user);
        return authJson({ ok: true, user: publicUserFields(merged) });
      }
      if (path === "/api/account/notifications" && method === "POST") {
        const session = await getAuthSession(env, request);
        if (!session) return json({ ok: false, error: "Not signed in.", code: "NO_SESSION" }, 401);
        const body = await readBody(request);
        const prefs = {};
        for (const k of ["orderUpdates", "productNews", "securityAlerts"]) {
          if (typeof body[k] === "boolean") prefs[k] = body[k];
        }
        const doc = await saveProfileDoc(env, session.user.uid, { prefs });
        return authJson({ ok: true, prefs: doc.prefs });
      }
      if (path === "/api/account/sessions" && method === "GET") {
        const session = await getAuthSession(env, request);
        if (!session) return json({ ok: false, error: "Not signed in.", code: "NO_SESSION" }, 401);
        const cookies = parseCookies(request);
        const list = await accountSessionsFor(env, session.user, cookies[AUTH_COOKIE_NAME]);
        return authJson({ ok: true, sessions: list });
      }
      if (path === "/api/account/sessions/revoke-others" && method === "POST") {
        const session = await getAuthSession(env, request);
        if (!session) return json({ ok: false, error: "Not signed in.", code: "NO_SESSION" }, 401);
        const cookies = parseCookies(request);
        const currentKey = AUTH_KV_PREFIX + (cookies[AUTH_COOKIE_NAME] || "");
        let revoked = 0;
        try {
          let done = false;
          let cursor;
          while (!done) {
            const it = await env.PLAYBEAT_KV.list({ prefix: AUTH_KV_PREFIX, cursor });
            for (const k of it.keys) {
              if (k.name === currentKey) continue;
              try {
                const raw = await env.PLAYBEAT_KV.get(k.name);
                if (!raw) continue;
                const rec = JSON.parse(raw);
                if (session.user.uid && rec.user && rec.user.uid === session.user.uid) {
                  await env.PLAYBEAT_KV.delete(k.name);
                  revoked++;
                }
              } catch {
              }
            }
            done = it.list_complete;
            cursor = it.cursor;
          }
        } catch {
        }
        return authJson({ ok: true, revoked });
      }
      if (path === "/api/account/orders" && method === "GET") {
        const session = await getAuthSession(env, request);
        if (!session) return json({ ok: false, error: "Not signed in.", code: "NO_SESSION" }, 401);
        const orders = await accountOrdersFor(env, session.user);
        return authJson({ ok: true, orders });
      }
'''
ADMIN_LOGIN_ANCHOR = '      if (path === "/api/admin/login" && method === "POST") {'
src = must_replace(src, ADMIN_LOGIN_ANCHOR, ACCOUNT_ROUTES_JS + ADMIN_LOGIN_ANCHOR, 'P2 account routes')

# ------------------------------------------------------------------ P3 /account route
LOGIN_ROUTE = '''    if (path === "/login" && method === "GET") {
      return loginPageResponse(env);
    }'''
ACCOUNT_ROUTE = LOGIN_ROUTE + '''
    if (path === "/account" && method === "GET") {
      return accountPageResponse(env, request);
    }'''
src = must_replace(src, LOGIN_ROUTE, ACCOUNT_ROUTE, 'P3 account route')

# ------------------------------------------------------------------ P4 chip + checkout bridge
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
  function enhanceModal() {
    var modal = document.querySelector(SEL);
    if (!modal) return;
    if (!modal.getAttribute("data-pb-bridge")) {
      modal.setAttribute("data-pb-bridge", "1");
      var bar = document.createElement("div");
      bar.style.cssText = "margin:0 0 12px;padding:10px 14px;border-radius:10px;border:1px solid #2c3f77;background:#050d24;color:#c6cede;font:13px/1.5 Inter,system-ui,-apple-system,sans-serif;";
      var u = window.PB_AUTH && window.PB_AUTH.user;
      if (u) {
        bar.innerHTML = '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;"><span>Signed in as <b style="color:#ffffff">' + escHtml(u.displayName || u.email || u.phoneNumber || "account") + '</b> - your orders and keys are saved to this account.</span><a href="/account" style="color:#8fa8ff;text-decoration:none;white-space:nowrap;">Manage account</a></div>';
      } else {
        bar.innerHTML = '<div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;"><span>Create an account so your orders and license keys stay in one place.</span><a href="/login?next=%2F" style="background:#7f9bff;color:#030a1f;border-radius:8px;padding:8px 14px;font-weight:600;text-decoration:none;white-space:nowrap;">Sign up / Sign in</a></div>';
      }
      modal.insertBefore(bar, modal.firstChild);
    }
    var u2 = window.PB_AUTH && window.PB_AUTH.user;
    if (u2) prefill(u2);
  }
  setInterval(enhanceModal, 800);
})();
</script>'''
start = src.index('var SIGNIN_CHIP_HTML = "')
term = src.index('";\n', start)
src = src[:start] + 'var SIGNIN_CHIP_HTML = ' + json.dumps(NEW_CHIP) + ';' + src[term + 2:]

# ------------------------------------------------------------------ P5 orders/manual session enrichment
MANUAL_OLD = '''      if (path === "/api/orders/manual" && method === "POST") {
        const body = await readBody(request);
        const { items, customerEmail, customerMobile, customerUid, manualChannel, manualReference, manualSenderAccount, currency } = body;'''
MANUAL_NEW = '''      if (path === "/api/orders/manual" && method === "POST") {
        const body = await readBody(request);
        const pbAuthSess = await getAuthSession(env, request);
        if (pbAuthSess && pbAuthSess.user && pbAuthSess.user.uid) {
          if (!body.customerUid) body.customerUid = pbAuthSess.user.uid;
          if (!body.customerEmail && pbAuthSess.user.email) body.customerEmail = pbAuthSess.user.email;
        }
        const { items, customerEmail, customerMobile, customerUid, manualChannel, manualReference, manualSenderAccount, currency } = body;'''
src = must_replace(src, MANUAL_OLD, MANUAL_NEW, 'P5 orders/manual enrichment')

# ------------------------------------------------------------------ P6 /api/auth/me merged with profile
ME_OLD = '        return json({ ok: true, user: session.user, createdAt: session.createdAt });'
ME_NEW = '''        const mergedUser = await mergeProfileIntoUser(env, session.user);
        return json({ ok: true, user: mergedUser, createdAt: session.createdAt });'''
src = must_replace(src, ME_OLD, ME_NEW, 'P6 me merge')

# ------------------------------------------------------------------ P7/P8/P9 login page template edits
# P7 boot(): redirect to ?next= when already signed in
BOOT_OLD = 'if (j.ok) { handled = true; showSignedIn(j.user); return; }'
BOOT_NEW = ('if (j.ok) { handled = true; showSignedIn(j.user); '
            'var nx = new URLSearchParams(location.search).get("next"); '
            'if (nx && nx.charAt(0) === "/" && nx.charAt(1) !== "/") location.replace(nx); return; }')
src = must_replace(src, BOOT_OLD, esc_for_template(BOOT_NEW), 'P7 boot next redirect')

# P8 sendTokenToServer(): redirect to ?next= after successful verify
SEND_OLD = 'showSignedIn(j.user);\\n    } else {'
SEND_NEW_JS = ('showSignedIn(j.user); var nx = new URLSearchParams(location.search).get("next"); '
               'if (nx && nx.charAt(0) === "/" && nx.charAt(1) !== "/") location.replace(nx);')
SEND_NEW = esc_for_template(SEND_NEW_JS) + '\\n    } else {'
src = must_replace(src, SEND_OLD, SEND_NEW, 'P8 verify next redirect')

# P9 signed-in card: add account link
CARD_OLD = '<a href=\\"/\\">Back to the store</a>'
CARD_NEW = '<a href=\\"/\\">Back to the store</a> &middot; <a href=\\"/account\\">Manage account</a>'
src = must_replace(src, CARD_OLD, CARD_NEW, 'P9 login account link')

WORKER.write_text(src)
print('patched OK; new size:', len(src))
