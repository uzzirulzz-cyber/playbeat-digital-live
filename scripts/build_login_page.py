#!/usr/bin/env python3
"""Build the redesigned /login page for playbeat.digital.

Takes the owner-uploaded "Sign in · Playbeat Digital.html" (design + polish
layer) and applies functional wiring:
- swaps the two embedded 401 KB PNG logos for one 42 KB WebP data URI
- adds robots noindex + theme-color to the head
- adds SMS code step + reCAPTCHA container to the phone panel
- adds a signed-in panel (reuses the design's .ok/.note/.socials/.btn classes)
- marks the pre-auth UI blocks with .auth-ui (hidden once signed in)
- replaces the demo <script> with the real Firebase auth module script
Output: /home/z/my-project/pbwork/login-page-redesign.html
"""
import re
from pathlib import Path

SRC = Path("/home/z/my-project/upload/Sign in · Playbeat Digital.html")
OUT = Path("/home/z/my-project/pbwork/login-page-redesign.html")
WEBP_URI = Path("/tmp/login_logo.webp.b64").read_text().strip()

lines = SRC.read_text(encoding="utf-8").splitlines()
giant = [i for i, l in enumerate(lines) if len(l) > 100000]
assert giant == [131, 142], f"unexpected giant line indices: {giant}"
assert lines[131].startswith('      <div class="logo"><img src="data:image/png;base64,')
assert lines[142].startswith('      <div class="logo mlogo"><img src="data:image/png;base64,')

def swap_logo(line: str) -> str:
    new, n = re.subn(r'data:image/png;base64,[A-Za-z0-9+/=]+', WEBP_URI, line, count=1)
    assert n == 1, "logo payload not found"
    return new

logo_desktop = swap_logo(lines[131])
logo_mlogo = swap_logo(lines[142])

# Reassemble without the two giant lines (0-indexed: 131 and 142)
body = lines[:131] + [logo_desktop] + lines[132:142] + [logo_mlogo] + lines[143:]
html = "\n".join(body) + "\n"

# ── head additions (hygiene, consistent with the live auth page) ──
html = html.replace(
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">',
    '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
    '<meta name="robots" content="noindex">\n'
    '<meta name="theme-color" content="#02061a">',
    1,
)
assert '<meta name="robots" content="noindex">' in html

# ── CSS: minimal functional additions before </style> ──
html = html.replace(
    "</style>",
    "\n/* functional (auth wiring): hide pre-auth blocks once signed in */\n"
    ".card.done .auth-ui{display:none}\n"
    "</style>",
    1,
)

# ── mark pre-auth blocks so they can be hidden when signed in ──
html = html.replace('<div class="socials">', '<div class="socials auth-ui">', 1)
html = html.replace('<div class="or">or use your phone or email</div>',
                    '<div class="or auth-ui">or use your phone or email</div>', 1)
html = html.replace('<div class="tabs" role="tablist">', '<div class="tabs auth-ui" role="tablist">', 1)
html = html.replace('<form id="pp" role="tabpanel" aria-labelledby="tp" novalidate>',
                    '<form id="pp" class="auth-ui" role="tabpanel" aria-labelledby="tp" novalidate>', 1)
html = html.replace('<form id="pe" role="tabpanel" aria-labelledby="te" hidden novalidate>',
                    '<form id="pe" class="auth-ui" role="tabpanel" aria-labelledby="te" hidden novalidate>', 1)

# ── phone panel: SMS code step + reCAPTCHA container (functional) ──
html = html.replace(
    '<button class="btn cta" type="submit">Send SMS code</button>',
    '<button class="btn cta" id="btn-send" type="submit">Send SMS code</button>\n'
    '        <div id="pb-recaptcha" hidden></div>\n'
    '        <div id="step-code" hidden>\n'
    '          <div class="fld"><label for="code">SMS code</label>\n'
    '            <input id="code" inputmode="numeric" maxlength="8" autocomplete="one-time-code" placeholder="6-digit code from SMS"></div>\n'
    '          <button class="btn cta" id="btn-confirm" type="button">Verify code</button>\n'
    '        </div>',
    1,
)
assert 'id="pb-recaptcha"' in html and 'id="step-code"' in html and 'id="btn-send"' in html

# ── email CTA id (for busy state) ──
html = html.replace(
    '<button class="btn cta" type="submit">Continue with email</button>',
    '<button class="btn cta" id="btn-email" type="submit">Continue with email</button>',
    1,
)

# ── signed-in panel (reuses design classes), before .msg ──
html = html.replace(
    '<div class="msg" id="msg" role="status" aria-live="polite"></div>',
    '<div id="done" hidden>\n'
    '        <div class="ok" id="ok-user">Signed in</div>\n'
    '        <p class="note" id="who"></p>\n'
    '        <div class="socials">\n'
    '          <a class="btn" href="/account">Manage account</a>\n'
    '          <a class="btn" href="/">Back to the store</a>\n'
    '          <button class="btn" id="btn-signout" type="button">Sign out</button>\n'
    '        </div>\n'
    '      </div>\n'
    '\n'
    '      <div class="msg" id="msg" role="status" aria-live="polite"></div>',
    1,
)
assert 'id="done"' in html and 'id="btn-signout"' in html

# ── replace the demo <script>…</script> with the real auth module ──
SCRIPT = '''<script type="module">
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
  authDomain: "spry-function-g6shk.firebaseapp.com",
  projectId: "spry-function-g6shk"
});
const auth = getAuth(app);

const $ = (s) => document.querySelector(s);
const msg = $("#msg");
const say = (t, isErr) => { msg.textContent = t || ""; msg.style.color = isErr ? "#ff8fa3" : "#3cc3ff"; };
const nextUrl = () => {
  const nx = new URLSearchParams(location.search).get("next");
  return nx && nx.charAt(0) === "/" && nx.charAt(1) !== "/" ? nx : null;
};

function friendly(e) {
  const c = String((e && (e.code || e.message)) || "");
  if (c.includes("operation-not-allowed")) return "This sign-in provider is not enabled yet in the Firebase console (Authentication > Sign-in method).";
  if (c.includes("unauthorized-domain")) return "This domain is not authorized in Firebase (Authentication > Settings > Authorized domains).";
  if (c.includes("popup-closed-by-user")) return "The sign-in window was closed before finishing.";
  if (c.includes("popup-blocked")) return "The browser blocked the popup. Allow popups for this site and try again.";
  if (c.includes("cancelled-popup-request")) return "Another sign-in window is already open.";
  if (c.includes("invalid-phone-number")) return "That phone number does not look valid. Use international format, e.g. +92 300 0000000.";
  if (c.includes("missing-verification-code") || c.includes("invalid-verification-code")) return "That SMS code is not correct. Check the message and try again.";
  if (c.includes("code-expired")) return "The SMS code expired. Request a new one.";
  if (c.includes("too-many-requests")) return "Too many attempts. Please wait a minute and try again.";
  if (c.includes("email-already-in-use")) return "in-use";
  if (c.includes("weak-password")) return "Password must be at least 6 characters.";
  if (c.includes("INVALID_LOGIN_CREDENTIALS") || c.includes("wrong-password") || c.includes("user-not-found") || c.includes("invalid-credential")) return "Email or password is incorrect.";
  if (c.includes("api-key-not-valid") || c.includes("app-not-authorized") || c.includes("invalid-api-key")) return "Firebase API key problem. Check the key configuration in the Firebase console.";
  return e && e.message ? e.message : "Sign-in failed. Please try again.";
}

/* tabs + password visibility (from the design) */
function tab(w) {
  const p = w === "p";
  $("#tp").setAttribute("aria-selected", p); $("#te").setAttribute("aria-selected", !p);
  $("#pp").hidden = !p; $("#pe").hidden = p; say("");
}
$("#tp").addEventListener("click", () => tab("p"));
$("#te").addEventListener("click", () => tab("e"));
$("#show").addEventListener("click", (e) => {
  const i = $("#pass"), s = i.type === "password";
  i.type = s ? "text" : "password";
  e.target.textContent = s ? "Hide" : "Show";
});

/* loading state (design class, real behavior) */
function busy(btn) {
  if (!btn) return () => {};
  btn.classList.add("loading");
  return () => btn.classList.remove("loading");
}

/* equalizer (from the design) */
(function(){const eq=$("#eq");if(!eq)return;
  for(let i=0;i<40;i++){const b=document.createElement("i"),m=1-Math.abs(i-19.5)/26;
    b.style.setProperty("--h",(.25+Math.random()*.75*m+.15).toFixed(2));
    b.style.setProperty("--d",(.7+Math.random()*.9).toFixed(2)+"s");
    b.style.setProperty("--l",(-Math.random()*1.6).toFixed(2)+"s");eq.appendChild(b)}})();
/* network canvas (from the design) */
(function(){const c=$("#net");if(!c)return;const x=c.getContext("2d");let W,H,P=[],mx=-999,my=-999;
  const still=matchMedia("(prefers-reduced-motion:reduce)").matches;
  function size(){const r=c.getBoundingClientRect(),d=Math.min(devicePixelRatio||1,2);W=r.width;H=r.height;c.width=W*d;c.height=H*d;x.setTransform(d,0,0,d,0,0);
    P=Array.from({length:Math.round(W*H/16000)},()=>({x:Math.random()*W,y:Math.random()*H,vx:(Math.random()-.5)*.35,vy:(Math.random()-.5)*.35,r:Math.random()*1.6+.8}))}
  function tick(){x.clearRect(0,0,W,H);
    for(const p of P){p.x+=p.vx;p.y+=p.vy;if(p.x<0||p.x>W)p.vx*=-1;if(p.y<0||p.y>H)p.vy*=-1;
      const dx=mx-p.x,dy=my-p.y,dd=Math.hypot(dx,dy);if(dd<160&&dd>1){p.x+=dx/dd*.5;p.y+=dy/dd*.5}}
    for(let i=0;i<P.length;i++){const a=P[i];
      for(let j=i+1;j<P.length;j++){const b=P[j],d=Math.hypot(a.x-b.x,a.y-b.y);
        if(d<130){x.strokeStyle="rgba(90,160,255,"+(.28*(1-d/130)).toFixed(3)+")";x.lineWidth=1;x.beginPath();x.moveTo(a.x,a.y);x.lineTo(b.x,b.y);x.stroke()}}
      x.fillStyle="rgba(150,215,255,.9)";x.shadowColor="#3cc3ff";x.shadowBlur=8;x.beginPath();x.arc(a.x,a.y,a.r,0,7);x.fill();x.shadowBlur=0}
    if(!still)requestAnimationFrame(tick)}
  c.parentElement.addEventListener("mousemove",e=>{const r=c.getBoundingClientRect();mx=e.clientX-r.left;my=e.clientY-r.top});
  c.parentElement.addEventListener("mouseleave",()=>{mx=my=-999});
  addEventListener("resize",size);size();tick()})();
/* card spotlight (from the design) */
(function(){const k=document.querySelector(".card");
  k.addEventListener("mousemove",e=>{const r=k.getBoundingClientRect();k.style.setProperty("--mx",(e.clientX-r.left)+"px");k.style.setProperty("--my",(e.clientY-r.top)+"px")})})();

/* signed-in state (reuses the design's .ok panel) */
function showDone(u) {
  const name = u.displayName || u.email || u.phoneNumber || "you";
  $("#ok-user").textContent = "Signed in as " + name;
  $("#who").textContent = [
    u.email ? u.email + (u.emailVerified ? "" : " (not verified)") : "",
    u.phoneNumber || ""
  ].filter(Boolean).join("  \\u00b7  ");
  document.querySelector(".card").classList.add("done");
  $("#done").hidden = false;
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
      showDone(j.user);
      const nx = nextUrl(); if (nx) location.replace(nx);
    } else {
      say("Server session failed: " + (j.error || res.status), true);
    }
  } catch (e) {
    say("Server session failed: " + e.message, true);
  }
}
onAuthStateChanged(auth, (user) => { if (user && !handled) sendTokenToServer(user); });

/* boot: existing cookie session? */
(async function boot() {
  try {
    const res = await fetch("/api/auth/me");
    if (res.ok) {
      const j = await res.json();
      if (j.ok) {
        handled = true;
        showDone(j.user);
        const nx = nextUrl(); if (nx) location.replace(nx);
        return;
      }
    }
  } catch (e) { /* not signed in */ }
})();

/* social providers */
for (const b of document.querySelectorAll("[data-provider]")) {
  b.addEventListener("click", async () => {
    say("");
    const end = busy(b);
    const p = b.dataset.provider;
    try {
      if (p === "google") await signInWithPopup(auth, new GoogleAuthProvider());
      else if (p === "github") await signInWithPopup(auth, new GithubAuthProvider());
      else if (p === "facebook") await signInWithPopup(auth, new FacebookAuthProvider());
      else say("Unknown provider.", true);
    } catch (e) { say(friendly(e), true); }
    finally { end(); }
  });
}

/* phone (SMS) */
let confirmation = null, verifier = null;
$("#pp").addEventListener("submit", async (e) => {
  e.preventDefault(); say("");
  const v = $("#phone").value.trim();
  if (!/^\\+?[0-9 ()-]{7,}$/.test(v)) return say("Enter your phone number with country code, like +1 555 000 0000.", true);
  const end = busy($("#btn-send"));
  try {
    $("#pb-recaptcha").hidden = false;
    verifier = verifier || new RecaptchaVerifier(auth, "pb-recaptcha", { size: "normal" });
    confirmation = await signInWithPhoneNumber(auth, v, verifier);
    $("#step-code").hidden = false;
    $("#btn-send").textContent = "Code sent \\u2014 send again";
    $("#code").focus();
    say("Code sent. Check your messages.");
  } catch (err) { say(friendly(err), true); }
  finally { end(); }
});
$("#btn-confirm").addEventListener("click", async () => {
  say("");
  const code = $("#code").value.trim();
  if (!confirmation || !code) return say("Request a code first, then enter it.", true);
  const end = busy($("#btn-confirm"));
  try { await confirmation.confirm(code); }
  catch (err) { say(friendly(err), true); }
  finally { end(); }
});

/* email (sign-up first, sign-in fallback — same as the live flow) */
$("#pe").addEventListener("submit", async (e) => {
  e.preventDefault(); say("");
  const email = $("#email").value.trim(), pass = $("#pass").value;
  if (!$("#email").validity.valid || !email) return say("Enter a valid email address.", true);
  if (pass.length < 6) return say("Your password needs at least 6 characters.", true);
  const end = busy($("#btn-email"));
  try {
    try { await createUserWithEmailAndPassword(auth, email, pass); }
    catch (err) {
      if (String(err && err.code).includes("email-already-in-use")) await signInWithEmailAndPassword(auth, email, pass);
      else throw err;
    }
  } catch (err) { say(friendly(err), true); }
  finally { end(); }
});

/* sign out */
$("#btn-signout").addEventListener("click", async () => {
  await fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
  try { await signOut(auth); } catch (e) { /* ignore */ }
  location.reload();
});
</script>'''

start = html.index("<script>")
end = html.index("</script>") + len("</script>")
html = html[:start] + SCRIPT + html[end:]

OUT.write_text(html, encoding="utf-8")
print(f"built {OUT} : {OUT.stat().st_size} bytes")

# sanity checks
t = OUT.read_text(encoding="utf-8")
for marker in [
    'const API_KEY = "__API_KEY__";',
    "id=\"net\"", "id=\"eq\"", 'class="sweep"', "Chakra+Petch",
    "signInWithPhoneNumber", "signInWithPopup", "createUserWithEmailAndPassword",
    "/api/auth/verify", "/api/auth/me", "/api/auth/logout",
    'data:image/webp;base64,',
]:
    assert marker in t, f"missing marker: {marker}"
assert 'data:image/png' not in t, "old PNG data URI still present"
assert t.count('__API_KEY__') == 1, "API key placeholder count != 1"
assert t.count('data:image/webp') == 2, "webp logo should appear twice (desktop + mlogo)"
print("all sanity checks passed")
