#!/usr/bin/env python3
"""Add passwordless Firebase admin login to the PlayBeat store worker:
1. ADMIN_ALLOWLIST_KEY + helpers (after isAdminProtectedPath)
2. /api/admin/login accepts {idToken} (Firebase) with allowlist check
3. /api/admin/allowlist GET/POST + /api/admin/allowlist/{email} DELETE
4. /firebase-bridge page (Firebase sign-in on the authorized storefront origin,
   hands idToken back to admin.playbeat.digital via postMessage)
"""
import re, shutil, sys

SRC = '/home/z/my-project/pbwork/worker.final.js'
BACKUP = '/home/z/my-project/scripts/worker_backup_pre_firebase_admin.js'

shutil.copy(SRC, BACKUP)
src = open(SRC, encoding='utf-8').read()

def one(anchor, replacement, label, mode='after'):
    global src
    n = src.count(anchor)
    if n != 1:
        print('ABORT %s: %d occurrences of anchor (expected 1)' % (label, n))
        sys.exit(1)
    if mode == 'after':
        src = src.replace(anchor, anchor + replacement)
    else:
        src = src.replace(anchor, replacement + anchor)
    print('OK', label)

# ── 1. allowlist helpers ─────────────────────────────────────────────
HELPERS = '''
var ADMIN_ALLOWLIST_KEY = "pb:admin:allowlist:v1";
async function adminAllowlistEntries(env) {
  try {
    const raw = await env.PLAYBEAT_KV.get(ADMIN_ALLOWLIST_KEY);
    const arr = raw ? JSON.parse(raw) : [];
    return Array.isArray(arr) ? arr : [];
  } catch {
    return [];
  }
}
__name(adminAllowlistEntries, "adminAllowlistEntries");
async function adminAllowlistHas(env, email, uid) {
  const entries = await adminAllowlistEntries(env);
  return entries.some((e) => {
    const em = String((e && e.email) || "").toLowerCase();
    const id = String((e && e.uid) || "");
    return (email && em && em === email) || (uid && id && id === uid);
  });
}
__name(adminAllowlistHas, "adminAllowlistHas");
async function adminAllowlistSave(env, entries) {
  await env.PLAYBEAT_KV.put(ADMIN_ALLOWLIST_KEY, JSON.stringify(entries.slice(0, 50)));
}
__name(adminAllowlistSave, "adminAllowlistSave");
'''
one('__name(isAdminProtectedPath, "isAdminProtectedPath");\n',
    HELPERS, '1 allowlist helpers')

# ── 2. admin login idToken path ──────────────────────────────────────
IDTOKEN_BLOCK = '''        if (body.idToken) {
          const lookup = await firebaseLookup(env, String(body.idToken));
          if (lookup.error || !lookup.user) {
            return json({ ok: false, error: "Firebase token invalid or expired.", code: "ADMIN_FIREBASE_TOKEN_INVALID" }, 401);
          }
          const fbEmail = String(lookup.user.email || "").toLowerCase();
          const fbUid = String(lookup.user.localId || "");
          const allowed = await adminAllowlistHas(env, fbEmail, fbUid);
          if (!allowed) {
            return json({ ok: false, error: "This Firebase account (" + (fbEmail || fbUid) + ") is not authorized for admin access. Add it under Integrations > Admin access first.", code: "ADMIN_NOT_ALLOWLISTED" }, 403);
          }
          loginThrottle(ip, true);
          const fbExpiresAtMs = Date.now() + ADMIN_SESSION_TTL_MS;
          const fbToken = await signAdminToken(env, fbExpiresAtMs);
          return json({ ok: true, token: fbToken, expiresAt: new Date(fbExpiresAtMs).toISOString(), via: "firebase", email: fbEmail });
        }
'''
one('''        const password = String(body.password || "");
        if (!password || password !== adminPassword(env)) {''',
    IDTOKEN_BLOCK, '2 admin login idToken path', mode='before')

# ── 3. allowlist endpoints (after admin login handler) ──────────────
ALLOWLIST_ROUTES = '''      if (path === "/api/admin/allowlist" && method === "GET") {
        return json({ ok: true, entries: await adminAllowlistEntries(env) });
      }
      if (path === "/api/admin/allowlist" && method === "POST") {
        const body = await readBody(request);
        const email = String(body.email || "").trim().toLowerCase();
        const uid = String(body.uid || "").trim();
        if (!/^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$/.test(email) && !uid) {
          return json({ error: "Provide a valid email address (or a Firebase uid)." }, 400);
        }
        const entries = await adminAllowlistEntries(env);
        const dupe = entries.some((e) => String((e && e.email) || "").toLowerCase() === email && email);
        if (dupe) return json({ ok: true, entries, duplicate: true });
        entries.push({ email, uid, addedAt: new Date().toISOString(), addedBy: "admin-panel" });
        await adminAllowlistSave(env, entries);
        return json({ ok: true, entries }, 201);
      }
      if (path.startsWith("/api/admin/allowlist/") && method === "DELETE") {
        const email = decodeURIComponent(path.slice("/api/admin/allowlist/".length)).toLowerCase();
        const entries = await adminAllowlistEntries(env);
        const next = entries.filter((e) => String((e && e.email) || "").toLowerCase() !== email);
        if (next.length === entries.length) return json({ error: "Allowlist entry not found." }, 404);
        await adminAllowlistSave(env, next);
        return json({ ok: true, entries: next });
      }
'''
one('''        return json({ ok: true, token, expiresAt: new Date(expiresAtMs).toISOString() });
      }
''',
    ALLOWLIST_ROUTES, '3 allowlist endpoints')

# ── 4. bridge page template + handler ───────────────────────────────
BRIDGE = r'''
var FIREBASE_BRIDGE_TEMPLATE = "<!doctype html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n<title>Admin Firebase sign-in &middot; Playbeat</title>\n<meta name=\"robots\" content=\"noindex\">\n<meta name=\"theme-color\" content=\"#030a1f\">\n<style>\n:root{color-scheme:dark}\n*{box-sizing:border-box}\nbody{margin:0;background:#030a1f;color:#e3e8f2;font:15px/1.6 Inter,system-ui,-apple-system,\"Segoe UI\",Roboto,Helvetica,Arial,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh}\n.card{background:#0a1636;border:1px solid #24335c;border-radius:14px;padding:26px 24px;width:min(92vw,380px);text-align:center}\n.brand{color:#fff;font-weight:700;font-size:17px}\n.brand span{color:#7f9bff}\n.sub{color:#8fa0c0;font-size:12.5px;margin:6px 0 18px}\n.btn{display:block;width:100%;background:#7f9bff;color:#030a1f;border:0;border-radius:10px;padding:12px 16px;font:600 14px/1 Inter,system-ui,sans-serif;cursor:pointer}\n.btn[disabled]{opacity:.6;cursor:default}\n.msg{margin-top:14px;font-size:13px;color:#c6cede;word-break:break-word}\n.ok{color:#9fd6a0}\n.bad{color:#ffb3c2}\n.small{margin-top:10px;font-size:11px;color:#7f8dab}\n</style>\n</head>\n<body>\n<div class=\"card\">\n  <div class=\"brand\">Playbeat<span> Admin</span></div>\n  <p class=\"sub\">Firebase sign-in bridge &mdash; runs on the storefront origin, then hands the token back to the admin console.</p>\n  <button class=\"btn\" id=\"go\">Continue with Google</button>\n  <p class=\"msg\" id=\"msg\" hidden></p>\n  <p class=\"small\">Only allow-listed admin emails can finish sign-in on the console.</p>\n</div>\n<script type=\"module\">\nimport { initializeApp } from \"https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js\";\nimport { getAuth, GoogleAuthProvider, signInWithPopup, signInWithRedirect, getRedirectResult, onAuthStateChanged } from \"https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js\";\n\nconst API_KEY = \"__API_KEY__\";\nconst app = initializeApp({ apiKey: API_KEY, authDomain: \"spry-function-g6shk.firebaseapp.com\", projectId: \"spry-function-g6shk\" });\nconst auth = getAuth(app);\nconst btn = document.getElementById(\"go\");\nconst msg = document.getElementById(\"msg\");\nlet sent = false;\n\nfunction show(text, cls) { msg.textContent = text; msg.className = \"msg \" + (cls || \"\"); msg.hidden = false; }\n\nasync function handOff(user) {\n  if (sent) return;\n  sent = true;\n  try {\n    const idToken = await user.getIdToken(true);\n    const email = user.email || \"\";\n    const uid = user.uid || \"\";\n    let openerAlive = false;\n    try { openerAlive = !!(window.opener && !window.opener.closed); } catch (e) { openerAlive = false; }\n    if (openerAlive) {\n      window.opener.postMessage({ type: \"pb_admin_firebase_token\", idToken, email, uid }, \"https://admin.playbeat.digital\");\n      show(\"Signed in as \" + (email || uid) + \". Token handed to the admin console &mdash; closing&hellip;\".replace(/&mdash;/g, \"\\u2014\").replace(/&hellip;/g, \"\\u2026\"), \"ok\");\n      setTimeout(function () { try { window.close(); } catch (e) {} }, 900);\n    } else {\n      show(\"Signed in, but the admin console window is no longer open. Close this window and retry from the console.\", \"bad\");\n      sent = false;\n    }\n  } catch (e) {\n    sent = false;\n    show(\"Token error: \" + ((e && e.message) || e), \"bad\");\n  }\n}\n\nonAuthStateChanged(auth, function (user) { if (user) handOff(user); });\ngetRedirectResult(auth).catch(function (e) { show(friendly2(e), \"bad\"); });\n\nbtn.addEventListener(\"click\", async function () {\n  btn.disabled = true;\n  msg.hidden = true;\n  try {\n    await signInWithPopup(auth, new GoogleAuthProvider());\n  } catch (e) {\n    const c = String((e && e.code) || \"\");\n    if (c.includes(\"popup-blocked\") || c.includes(\"cancelled-popup-request\")) {\n      try { await signInWithRedirect(auth, new GoogleAuthProvider()); return; } catch (e2) { show(friendly2(e2), \"bad\"); }\n    } else if (!c.includes(\"popup-closed-by-user\")) {\n      show(friendly2(e), \"bad\");\n    } else {\n      show(\"Google window closed before finishing.\", \"bad\");\n    }\n    btn.disabled = false;\n  }\n});\n\nfunction friendly2(e) {\n  const c = String((e && (e.code || e.message)) || \"\");\n  if (c.includes(\"unauthorized-domain\")) return \"playbeat.digital is not authorized in Firebase (Authentication > Settings > Authorized domains).\";\n  if (c.includes(\"operation-not-allowed\")) return \"Google sign-in is disabled for this Firebase project.\";\n  if (c.includes(\"popup-blocked\")) return \"The browser blocked the popup. Allow popups and retry.\";\n  return (e && e.message) || \"Sign-in failed.\";\n}\n</script>\n</body>\n</html>\n";
async function firebaseBridgeResponse(env) {
  const apiKey = await firebaseApiKey(env);
  if (!apiKey) {
    return new Response(LOGIN_NOT_CONFIGURED_HTML, {
      headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" }
    });
  }
  const html = FIREBASE_BRIDGE_TEMPLATE.replace("__API_KEY__", () => apiKey);
  return new Response(html, {
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" }
  });
}
__name(firebaseBridgeResponse, "firebaseBridgeResponse");
'''
one('__name(loginPageResponse, "loginPageResponse");\n',
    BRIDGE, '4 bridge template + handler')

# ── 5. route for /firebase-bridge ────────────────────────────────────
one('''    if (path === "/login" && method === "GET") {
      return loginPageResponse(env);
    }
''',
    '''    if (path === "/firebase-bridge" && method === "GET") {
      return firebaseBridgeResponse(env);
    }
''', '5 firebase-bridge route')

open(SRC, 'w', encoding='utf-8').write(src)
print('worker.final.js patched:', len(src), 'bytes')

import subprocess
r = subprocess.run(['node', '--check', SRC], capture_output=True, text=True)
print('node --check:', 'PASS' if r.returncode == 0 else 'FAIL\n' + r.stderr[:600])
sys.exit(r.returncode)
