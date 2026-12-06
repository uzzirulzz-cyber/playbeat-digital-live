#!/usr/bin/env python3
"""Patch worker.final.js with Firebase Authentication:

- GET  /login              worker-rendered sign-in page (Google, GitHub,
                           Facebook, Phone SMS, Email/password)
- POST /api/auth/verify    Firebase ID token -> accounts:lookup -> KV session
- GET  /api/auth/me        cookie session -> user
- POST /api/auth/logout    delete session + clear cookie
- Sign-in chip injected into storefront HTML (HTMLRewriter, skip /admin)
"""
import json
from pathlib import Path

WORKER = Path('/home/z/my-project/pbwork/worker.final.js')
src = WORKER.read_text()

FIREBASE_PROJECT = 'spry-function-g6shk'


def must_replace(text, anchor, new, label):
    count = text.count(anchor)
    assert count == 1, f'{label}: anchor found {count} times (need exactly 1)'
    return text.replace(anchor, new)


# ---------------------------------------------------------------- login page
LOGIN_PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sign in &middot; Playbeat Digital</title>
<meta name="robots" content="noindex">
<meta name="theme-color" content="#030a1f">
<style>
:root{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:#030a1f;color:#e3e8f2;font:16px/1.75 Inter,system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
.wrap{max-width:460px;margin:0 auto;padding:0 20px}
.site-head{border-bottom:1px solid #1d2742;background:#050d24}
.site-head .wrap2{max-width:960px;margin:0 auto;padding:0 20px;display:flex;align-items:center;justify-content:space-between;height:64px}
.brand{color:#fff;font-weight:700;font-size:18px;text-decoration:none;letter-spacing:.2px}
.brand span{color:#7f9bff}
main{padding:48px 0 64px}
h1{font-size:28px;margin:0 0 6px;color:#fff}
p{color:#b9c2d4}
.meta-line{color:#8fa0c0;font-size:13px;margin:0 0 18px}
.card{background:#0a1636;border:1px solid #24335c;border-radius:14px;padding:24px 22px;margin:18px 0}
.card[hidden]{display:none}
.btn{display:block;width:100%;background:#101c3f;color:#fff;border:1px solid #2c3f77;border-radius:10px;padding:12px 16px;font:600 15px/1 Inter,system-ui,sans-serif;cursor:pointer;text-align:center;margin:10px 0;transition:background .15s}
.btn:hover{background:#16264f}
.btn.primary{background:#7f9bff;border-color:#7f9bff;color:#030a1f}
.btn.primary:hover{background:#93aaff}
.btn.ghost{background:transparent;color:#c6cede}
.divider{color:#8fa0c0;font-size:12px;text-transform:uppercase;letter-spacing:1.4px;text-align:center;margin:20px 0 8px}
input{width:100%;background:#050d24;border:1px solid #2c3f77;border-radius:10px;color:#eef2ff;padding:11px 14px;font:15px/1.4 Inter,system-ui,sans-serif;margin:8px 0;outline:none}
input:focus{border-color:#7f9bff}
#pb-recaptcha{margin:12px 0}
#pb-error{background:#3a1420;border:1px solid #a03050;color:#ffb3c2;border-radius:10px;padding:10px 14px;font-size:14px;margin:14px 0 0}
#pb-error[hidden]{display:none}
.muted{color:#8fa0c0;font-size:13px}
a{color:#8fa8ff}
footer{border-top:1px solid #1d2742;padding:22px 0 44px;color:#7f8dab;font-size:13px;text-align:center}
.si-name{color:#fff;font-size:22px;margin:0 0 4px}
.si-detail{color:#c6cede;font-size:14px;margin:0 0 6px;word-break:break-all}
</style>
</head>
<body>
<header class="site-head">
  <div class="wrap2">
    <a class="brand" href="/">Playbeat<span>Digital</span></a>
    <a class="muted" href="/">Home</a>
  </div>
</header>
<main class="wrap">
  <h1>Sign in</h1>
  <p class="meta-line">Your account is created automatically the first time you sign in.</p>

  <div class="card" id="card-checking"><p class="muted">Checking your session&hellip;</p></div>

  <div class="card" id="card-providers" hidden>
    <button class="btn" id="btn-google">Continue with Google</button>
    <button class="btn" id="btn-github">Continue with GitHub</button>
    <button class="btn" id="btn-facebook">Continue with Facebook</button>

    <div class="divider">or phone (SMS)</div>
    <input id="phone" type="tel" autocomplete="tel" placeholder="+1 555 000 0000">
    <button class="btn ghost" id="btn-send-code">Send SMS code</button>
    <div id="pb-recaptcha"></div>
    <div id="step-code" hidden>
      <input id="code" inputmode="numeric" maxlength="8" placeholder="6-digit code from SMS">
      <button class="btn ghost" id="btn-confirm">Verify code</button>
    </div>

    <div class="divider">or email</div>
    <input id="email" type="email" autocomplete="email" placeholder="you@example.com">
    <input id="password" type="password" autocomplete="current-password" placeholder="Password (min. 6 characters)">
    <button class="btn ghost" id="btn-email">Continue with email</button>
    <p class="muted">First time with email? We create the account automatically; if it already exists we sign you in.</p>

    <div id="pb-error" hidden></div>
  </div>

  <div class="card" id="card-signedin" hidden>
    <h2 class="si-name" id="si-name"></h2>
    <p class="si-detail" id="si-detail"></p>
    <p class="muted">You are signed in on this device.</p>
    <button class="btn primary" id="btn-signout">Sign out</button>
    <a href="/">Back to the store</a>
  </div>
</main>
<footer>Playbeat Digital &middot; <a href="https://playbeat.digital">playbeat.digital</a> &middot; <a href="/privacy">Privacy</a> &middot; <a href="/terms">Terms</a></footer>

<script type="module">
import { initializeApp } from "https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js";
import {
  getAuth, GoogleAuthProvider, GithubAuthProvider, FacebookAuthProvider,
  signInWithPopup, signInWithPhoneNumber, RecaptchaVerifier,
  signInWithEmailAndPassword, createUserWithEmailAndPassword,
  onAuthStateChanged, signOut
} from "https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js";

const API_KEY = "__API_KEY__";
const app = initializeApp({
  apiKey: API_KEY,
  authDomain: "PROJECT.firebaseapp.com",
  projectId: "PROJECT"
});
const auth = getAuth(app);

const $ = (id) => document.getElementById(id);
const err = $("pb-error");
function showError(msg) { err.textContent = msg; err.hidden = false; }
function clearError() { err.hidden = true; }
function setCard(which) {
  for (const id of ["card-checking", "card-providers", "card-signedin"]) {
    $(id).hidden = id !== which;
  }
}
function friendly(e) {
  const c = String((e && (e.code || e.message)) || "");
  if (c.includes("operation-not-allowed")) return "This sign-in provider is not enabled yet in the Firebase console (Authentication > Sign-in method).";
  if (c.includes("unauthorized-domain")) return "This domain is not authorized in Firebase (Authentication > Settings > Authorized domains).";
  if (c.includes("popup-closed-by-user")) return "The sign-in window was closed before finishing.";
  if (c.includes("popup-blocked")) return "The browser blocked the popup. Allow popups for this site and try again.";
  if (c.includes("cancelled-popup-request")) return "Another sign-in window is already open.";
  if (c.includes("invalid-phone-number")) return "That phone number does not look valid. Use international format, e.g. +1 555 000 0000.";
  if (c.includes("missing-verification-code") || c.includes("invalid-verification-code")) return "That SMS code is not correct. Check the message and try again.";
  if (c.includes("code-expired")) return "The SMS code expired. Request a new one.";
  if (c.includes("too-many-requests")) return "Too many attempts. Please wait a minute and try again.";
  if (c.includes("email-already-in-use")) return "in-use";
  if (c.includes("weak-password")) return "Password must be at least 6 characters.";
  if (c.includes("INVALID_LOGIN_CREDENTIALS") || c.includes("wrong-password") || c.includes("user-not-found") || c.includes("invalid-credential")) return "Email or password is incorrect.";
  if (c.includes("api-key-not-valid") || c.includes("app-not-authorized") || c.includes("invalid-api-key")) return "Firebase API key problem. Check the key configuration in the Firebase console.";
  return e && e.message ? e.message : "Sign-in failed. Please try again.";
}

function showSignedIn(user) {
  $("si-name").textContent = user.displayName || user.email || user.phoneNumber || "Signed in";
  const bits = [];
  if (user.email) bits.push(user.email + (user.emailVerified ? "" : " (not verified)"));
  if (user.phoneNumber) bits.push(user.phoneNumber);
  if (user.uid) bits.push("ID " + user.uid.slice(0, 10) + "...");
  $("si-detail").textContent = bits.join(" - ");
  setCard("card-signedin");
}

let handled = false;
async function sendTokenToServer(fbUser) {
  try {
    const idToken = await fbUser.getIdToken(true);
    const res = await fetch("/api/auth/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ idToken })
    });
    const j = await res.json().catch(() => ({}));
    if (res.ok && j.ok) {
      handled = true;
      showSignedIn(j.user);
    } else {
      showError("Server session failed: " + (j.error || res.status));
    }
  } catch (e) {
    showError("Server session failed: " + e.message);
  }
}

onAuthStateChanged(auth, (user) => {
  if (user && !handled) sendTokenToServer(user);
});

(async function boot() {
  try {
    const res = await fetch("/api/auth/me");
    if (res.ok) {
      const j = await res.json();
      if (j.ok) { handled = true; showSignedIn(j.user); return; }
    }
  } catch (e) { /* not signed in */ }
  setCard("card-providers");
})();

$("btn-google").addEventListener("click", async () => {
  clearError();
  try { await signInWithPopup(auth, new GoogleAuthProvider()); }
  catch (e) { showError(friendly(e)); }
});
$("btn-github").addEventListener("click", async () => {
  clearError();
  try { await signInWithPopup(auth, new GithubAuthProvider()); }
  catch (e) { showError(friendly(e)); }
});
$("btn-facebook").addEventListener("click", async () => {
  clearError();
  try { await signInWithPopup(auth, new FacebookAuthProvider()); }
  catch (e) { showError(friendly(e)); }
});

let confirmation = null;
let verifier = null;
$("btn-send-code").addEventListener("click", async () => {
  clearError();
  const phone = $("phone").value.trim();
  if (!phone.startsWith("+")) {
    showError("Include the country code, e.g. +1 555 000 0000.");
    return;
  }
  try {
    verifier = verifier || new RecaptchaVerifier(auth, "pb-recaptcha", { size: "normal" });
    confirmation = await signInWithPhoneNumber(auth, phone, verifier);
    $("step-code").hidden = false;
    $("btn-send-code").textContent = "Code sent - send again";
    $("code").focus();
  } catch (e) { showError(friendly(e)); }
});
$("btn-confirm").addEventListener("click", async () => {
  clearError();
  const code = $("code").value.trim();
  if (!confirmation || !code) { showError("Request a code first, then enter it."); return; }
  try { await confirmation.confirm(code); }
  catch (e) { showError(friendly(e)); }
});

$("btn-email").addEventListener("click", async () => {
  clearError();
  const email = $("email").value.trim();
  const password = $("password").value;
  if (!email || password.length < 6) { showError("Enter an email and a password of at least 6 characters."); return; }
  try {
    try {
      await createUserWithEmailAndPassword(auth, email, password);
    } catch (e) {
      if (String(e && e.code).includes("email-already-in-use")) {
        await signInWithEmailAndPassword(auth, email, password);
      } else {
        throw e;
      }
    }
  } catch (e) { showError(friendly(e)); }
});

$("btn-signout").addEventListener("click", async () => {
  await fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
  try { await signOut(auth); } catch (e) { /* ignore */ }
  location.reload();
});
</script>
</body>
</html>
""".replace('PROJECT', FIREBASE_PROJECT)

CHIP = """<div id="pb-auth-chip" style="position:fixed;right:18px;bottom:18px;z-index:2147483000;"><a id="pb-auth-chip-link" href="/login" style="display:inline-block;background:#101c3f;color:#ffffff;border:1px solid #2c3f77;border-radius:999px;padding:10px 18px;font:600 14px/1 Inter,system-ui,-apple-system,sans-serif;text-decoration:none;box-shadow:0 6px 24px rgba(0,0,0,0.45);">Sign in</a></div>
<script>
(function () {
  var link = document.getElementById("pb-auth-chip-link");
  if (!link) return;
  fetch("/api/auth/me").then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
    if (j && j.ok && j.user) {
      var u = j.user;
      link.textContent = u.displayName || u.email || u.phoneNumber || "Account";
    }
  }).catch(function () {});
})();
</script>"""

HELPERS_JS = """var FIREBASE_KV_KEY = "pb:firebase:key:v1";
var AUTH_COOKIE_NAME = "pb_auth";
var AUTH_SESSION_TTL = 60 * 60 * 24 * 7;
var AUTH_KV_PREFIX = "pb:auth:s:";
var FIREBASE_PROJECT_ID = "spry-function-g6shk";
var FIREBASE_AUTH_DOMAIN = "spry-function-g6shk.firebaseapp.com";
var LOGIN_PAGE_TEMPLATE = {LOGIN_PAGE};
var SIGNIN_CHIP_HTML = {CHIP};
async function firebaseApiKey(env) {
  const fromSecret = String(env?.FIREBASE_API_KEY || "").trim();
  if (fromSecret) return fromSecret;
  try {
    return String((await env.PLAYBEAT_KV.get(FIREBASE_KV_KEY)) || "").trim();
  } catch {
    return "";
  }
}
__name(firebaseApiKey, "firebaseApiKey");
function parseCookies(request) {
  const header = request.headers.get("cookie") || "";
  const out = {};
  for (const part of header.split(";")) {
    const idx = part.indexOf("=");
    if (idx < 0) continue;
    out[part.slice(0, idx).trim()] = part.slice(idx + 1).trim();
  }
  return out;
}
__name(parseCookies, "parseCookies");
async function firebaseLookup(env, idToken) {
  const key = await firebaseApiKey(env);
  if (!key) return { error: "FIREBASE_NOT_CONFIGURED" };
  let res;
  try {
    res = await fetch(
      "https://identitytoolkit.googleapis.com/v1/accounts:lookup?key=" + encodeURIComponent(key),
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ idToken })
      }
    );
  } catch (err) {
    return { error: "FIREBASE_LOOKUP_FAILED" };
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok || !data.users || !data.users[0]) {
    return { error: (data.error && data.error.message) || "INVALID_ID_TOKEN" };
  }
  return { user: data.users[0] };
}
__name(firebaseLookup, "firebaseLookup");
function authPublicUser(u) {
  return {
    uid: u.localId || "",
    email: u.email || "",
    emailVerified: !!u.emailVerified,
    displayName: u.displayName || "",
    photoUrl: u.photoUrl || "",
    phoneNumber: u.phoneNumber || "",
    provider: (u.providerUserInfo && u.providerUserInfo[0] && u.providerUserInfo[0].providerId) || ""
  };
}
__name(authPublicUser, "authPublicUser");
async function createAuthSession(env, fbUser) {
  const bytes = new Uint8Array(32);
  crypto.getRandomValues(bytes);
  const token = [...bytes].map((b) => b.toString(16).padStart(2, "0")).join("");
  const record = { user: authPublicUser(fbUser), createdAt: new Date().toISOString() };
  await env.PLAYBEAT_KV.put(AUTH_KV_PREFIX + token, JSON.stringify(record), {
    expirationTtl: AUTH_SESSION_TTL
  });
  return { token, record };
}
__name(createAuthSession, "createAuthSession");
async function getAuthSession(env, request) {
  const cookies = parseCookies(request);
  const token = cookies[AUTH_COOKIE_NAME];
  if (!token) return null;
  try {
    const raw = await env.PLAYBEAT_KV.get(AUTH_KV_PREFIX + token);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    return { token: token, user: parsed.user, createdAt: parsed.createdAt };
  } catch {
    return null;
  }
}
__name(getAuthSession, "getAuthSession");
function authSessionCookie(token) {
  return AUTH_COOKIE_NAME + "=" + token + "; Path=/; Max-Age=" + AUTH_SESSION_TTL + "; HttpOnly; Secure; SameSite=Lax";
}
__name(authSessionCookie, "authSessionCookie");
function authClearCookie() {
  return AUTH_COOKIE_NAME + "=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax";
}
__name(authClearCookie, "authClearCookie");
function authJson(data, status, extraHeaders) {
  const headers = {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store"
  };
  if (extraHeaders) {
    for (const k of Object.keys(extraHeaders)) headers[k] = extraHeaders[k];
  }
  return new Response(JSON.stringify(data), { status: status, headers: headers });
}
__name(authJson, "authJson");
var LOGIN_NOT_CONFIGURED_HTML = "<!doctype html><html lang=\\"en\\"><head><meta charset=\\"utf-8\\"><meta name=\\"viewport\\" content=\\"width=device-width, initial-scale=1\\"><title>Sign in &middot; Playbeat Digital</title></head><body style=\\"margin:0;background:#030a1f;color:#e3e8f2;font:16px/1.75 Inter,system-ui,sans-serif\\"><div style=\\"max-width:460px;margin:60px auto;padding:0 20px\\"><h1 style=\\"font-size:26px;color:#fff\\">Sign in</h1><div style=\\"background:#3a1420;border:1px solid #a03050;color:#ffb3c2;border-radius:10px;padding:14px 18px;margin:18px 0\\">Authentication is not configured yet: the Firebase API key is missing on the server. Set the FIREBASE_API_KEY secret (or the KV key pb:firebase:key:v1) and reload.</div><a style=\\"color:#8fa8ff\\" href=\\"/\\">Back to the store</a></div></body></html>";
async function loginPageResponse(env) {
  const key = await firebaseApiKey(env);
  if (!key) {
    return new Response(LOGIN_NOT_CONFIGURED_HTML, {
      headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" }
    });
  }
  const html = LOGIN_PAGE_TEMPLATE.replace("__API_KEY__", key);
  return new Response(html, {
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store" }
  });
}
__name(loginPageResponse, "loginPageResponse");
"""

AUTH_ROUTES_JS = """      if (path === "/api/auth/verify" && method === "POST") {
        const body = await readBody(request);
        const idToken = String(body.idToken || "").trim();
        if (!idToken) {
          return json({ ok: false, error: "idToken is required." }, 400);
        }
        const lookup = await firebaseLookup(env, idToken);
        if (lookup.error || !lookup.user) {
          return json(
            { ok: false, error: lookup.error || "INVALID_ID_TOKEN", code: "FIREBASE_TOKEN_INVALID" },
            401
          );
        }
        const session = await createAuthSession(env, lookup.user);
        return authJson({ ok: true, user: session.record.user }, 200, {
          "Set-Cookie": authSessionCookie(session.token)
        });
      }
      if (path === "/api/auth/me" && method === "GET") {
        const session = await getAuthSession(env, request);
        if (!session) {
          return json({ ok: false, error: "Not signed in.", code: "NO_SESSION" }, 401);
        }
        return json({ ok: true, user: session.user, createdAt: session.createdAt });
      }
      if (path === "/api/auth/logout" && method === "POST") {
        const cookies = parseCookies(request);
        const token = cookies[AUTH_COOKIE_NAME];
        if (token) {
          try {
            await env.PLAYBEAT_KV.delete(AUTH_KV_PREFIX + token);
          } catch {
          }
        }
        return authJson({ ok: true }, 200, { "Set-Cookie": authClearCookie() });
      }
"""

SPA_FALLBACK_OLD = """    if (!path.startsWith("/api/")) {
      return env.ASSETS.fetch(request);
    }"""

SPA_FALLBACK_NEW = """    if (!path.startsWith("/api/")) {
      const assetsRes = await env.ASSETS.fetch(request);
      const contentType = assetsRes.headers.get("content-type") || "";
      if (path.startsWith("/admin") || !contentType.includes("text/html") || !assetsRes.body) {
        return assetsRes;
      }
      return new HTMLRewriter().on("body", {
        element(body) {
          body.append(SIGNIN_CHIP_HTML, { html: true });
        }
      }).transform(assetsRes);
    }"""

LOGIN_ROUTE_OLD = """    if (path === "/terms" && method === "GET") {
      return legalPageResponse(TERMS_HTML);
    }"""

LOGIN_ROUTE_NEW = """    if (path === "/terms" && method === "GET") {
      return legalPageResponse(TERMS_HTML);
    }
    if (path === "/login" && method === "GET") {
      return loginPageResponse(env);
    }"""

ANCHOR_HELPERS = 'var worker_src_default = {'
ANCHOR_AUTH_ROUTES = '      if (path === "/api/admin/login" && method === "POST") {'

# ---- apply patches ----
helpers_block = (HELPERS_JS
                 .replace('{LOGIN_PAGE}', json.dumps(LOGIN_PAGE))
                 .replace('{CHIP}', json.dumps(CHIP)))

src = must_replace(src, ANCHOR_HELPERS, helpers_block + '\nvar worker_src_default = {', 'helpers')
src = must_replace(src, LOGIN_ROUTE_OLD, LOGIN_ROUTE_NEW, 'login route')
src = must_replace(src, ANCHOR_AUTH_ROUTES, AUTH_ROUTES_JS + ANCHOR_AUTH_ROUTES, 'auth api routes')
src = must_replace(src, SPA_FALLBACK_OLD, SPA_FALLBACK_NEW, 'spa fallback')

WORKER.write_text(src)
print('patched OK; new size:', len(src))
