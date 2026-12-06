
const USER = __ACCOUNT_USER__;
const API_KEY = "__API_KEY__";
const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
const esc = (s) => String(s === undefined || s === null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const toast = (t) => { const e = $("#toast"); e.textContent = t; e.classList.add("on"); clearTimeout(toast.t); toast.t = setTimeout(() => e.classList.remove("on"), 2400); };

/* ---------- session user helpers ---------- */
const providerLabel = (p) => ({ "password": "Email", "google.com": "Google", "github.com": "GitHub", "facebook.com": "Facebook", "phone": "Phone SMS" }[p] || (p ? p : "Email"));
const fmtDay = (v) => { const d = new Date(v || ""); return isNaN(d) ? String(v || "\u2013") : d.toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" }); };
const fmtMonth = (v) => { const d = new Date(v || ""); return isNaN(d) ? "\u2013" : d.toLocaleDateString("en-US", { month: "short", year: "numeric" }); };
const fmtStamp = (v) => String(v || "").replace("T", " ").slice(0, 16);

/* ---------- nav ---------- */
const titles = { profile: "Profile", orders: "Orders", downloads: "Downloads", receipts: "Receipts", security: "Security" };
function go() {
  const id = titles[location.hash.slice(1)] ? location.hash.slice(1) : "profile";
  $$("main>section").forEach((s) => { s.hidden = s.id !== id; if (s.id === id) { s.classList.remove("fade"); void s.offsetWidth; s.classList.add("fade"); } });
  $$(".nav button").forEach((b) => b.dataset.go === id ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current"));
  $("#title").textContent = titles[id];
  $$("[data-w]").forEach((i) => { i.style.width = "0"; setTimeout(() => { i.style.width = i.dataset.w + "%"; }, 60); });
  scrollTo(0, 0);
}
$$(".nav button").forEach((b) => b.onclick = () => { location.hash = b.dataset.go; });
addEventListener("hashchange", go);
$("#bell").onclick = () => toast("No new notifications right now.");

/* ---------- sidebar identity ---------- */
(function paintPlan() {
  $("#planTier").textContent = USER.emailVerified ? "Verified account" : "My account";
  $("#planMeta").textContent = USER.since ? ("Member since " + fmtMonth(USER.since) + " \u00b7 " + providerLabel(USER.provider) + " sign-in") : (providerLabel(USER.provider) + " sign-in");
})();

/* ---------- cover equalizer ---------- */
for (let i = 0; i < 26; i++) { const b = document.createElement("i"); b.style.setProperty("--h", (.2 + Math.random() * .8).toFixed(2)); b.style.setProperty("--d", (.6 + Math.random() * .9).toFixed(2) + "s"); b.style.animationDelay = (-Math.random() * 1.5) + "s"; $("#eqs").appendChild(b); }

/* ---------- profile form + paint ---------- */
let photo = "";
const PHOTO_KEY = "pb_account_photo";
try { photo = localStorage.getItem(PHOTO_KEY) || ""; } catch (e) {}
if (!photo && USER.photoUrl) photo = USER.photoUrl;
const ini = (s) => String(s || "?").trim().split(/\s+/).slice(0, 2).map((w) => (w[0] || "").toUpperCase()).join("") || "?";

function fill() {
  $("#name").value = USER.displayName || "";
  $("#phone").value = USER.phone || USER.phoneNumber || "";
  $("#email").value = USER.email || "Not set";
  $("#tz").value = USER.timezone || "";
  $("#company").value = USER.company || "";
  $("#role").value = USER.role || "";
  $("#bio").value = USER.bio || "";
}
fill();

function paint() {
  const label = $("#name").value.trim() || USER.email || "Account";
  ["#avTop", "#avBig"].forEach((sel) => { const a = $(sel); a.textContent = photo ? "" : ini(label); a.style.backgroundImage = photo ? 'url("' + photo + '")' : ""; });
  $("#hName").textContent = label;
  $("#hProvider").textContent = providerLabel(USER.provider);
  const v = $("#hVerified");
  v.textContent = USER.emailVerified ? "Email verified" : "Email not verified";
  v.className = USER.emailVerified ? "tag ok" : "tag warn";
  $("#hMeta").textContent = [$("#role").value.trim(), $("#company").value.trim()].filter(Boolean).join(" \u00b7 ") || "Add your job title and company in Personal details.";
  $("#cnt").textContent = $("#bio").value.length + " / 200 characters";
  const filled = ["#name", "#phone", "#company", "#role", "#tz", "#bio"].filter((s) => $(s).value.trim()).length + (photo ? 1 : 0) + (USER.emailVerified ? 1 : 0);
  const pct = Math.round(filled / 8 * 100);
  $("#pct").textContent = pct + "%";
  $("#pr").style.strokeDashoffset = 264 * (1 - pct / 100);
  $("#pstr").textContent = pct === 100 ? "Looking good. Your profile is complete." : "Fill in the empty fields to reach 100%.";
}
["name", "phone", "company", "role", "tz", "bio"].forEach((k) => $("#" + k).addEventListener("input", paint));
paint();

$("#chg").onclick = () => $("#file").click();
$("#file").onchange = (e) => {
  const f = e.target.files[0]; if (!f) return;
  if (f.size > 2e6) return toast("Choose an image under 2 MB.");
  const r = new FileReader();
  r.onload = () => { photo = r.result; try { localStorage.setItem(PHOTO_KEY, photo); } catch (err) {} paint(); toast("Photo updated on this device."); };
  r.readAsDataURL(f);
};

$("#form").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!$("#name").value.trim()) return toast("Enter your full name.");
  const btn = $("#saveBtn"); btn.disabled = true;
  try {
    const res = await fetch("/api/account/profile", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        displayName: $("#name").value.trim(),
        phone: $("#phone").value.trim(),
        company: $("#company").value.trim(),
        role: $("#role").value.trim(),
        timezone: $("#tz").value,
        bio: $("#bio").value.trim()
      })
    });
    const j = await res.json().catch(() => ({}));
    if (!res.ok || !j.ok) throw new Error(j.error || res.status);
    Object.assign(USER, j.user || {});
    fill(); paint();
    toast("Profile saved.");
  } catch (err) {
    toast("Could not save your profile. Please try again.");
  } finally { btn.disabled = false; }
});
$("#reset").onclick = () => { fill(); paint(); toast("Changes discarded."); };

/* ---------- notifications ---------- */
$$("[data-notif]").forEach((box) => {
  const k = box.dataset.notif;
  box.checked = !!(USER.prefs && USER.prefs[k]);
  box.addEventListener("change", async () => {
    const want = box.checked;
    try {
      const res = await fetch("/api/account/notifications", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ [k]: want })
      });
      if (!res.ok) throw 0;
      toast("Preference saved.");
    } catch (e) { box.checked = !want; toast("Could not save that preference."); }
  });
});

/* ---------- orders ---------- */
const isPaid = (s) => /^(PAID|DELIVER|COMPLETE)/.test(String(s || ""));
const isPending = (s) => /^PENDING/.test(String(s || ""));
const isProblem = (s) => /^(CANCEL|REFUND|EXPIR|FAIL)/.test(String(s || ""));
const statusTag = (s) => {
  const v = String(s || "UNKNOWN");
  const cls = isPending(s) ? "warn" : isPaid(s) ? "ok" : isProblem(s) ? "ret" : "off";
  return '<span class="tag ' + cls + '">' + esc(v) + "</span>";
};
const moneyOf = (o) => o.currency === "PKR" ? "\u20a8 " + Number(o.totalPkr || 0).toLocaleString() : "$ " + Number(o.totalUsd || 0).toFixed(2);
const keyText = (k) => typeof k === "string" ? k : (k && (k.key || k.licenseKey || k.code)) || "";
const itemsText = (o) => (o.items || []).map((it) => esc(it.name || it.title || it.productId || "Item") + ((it.qty || it.quantity || 1) > 1 ? " \u00d7 " + (it.qty || it.quantity) : "")).join(" \u00b7 ") || "Items";
let ORDERS = null, ORD_ERR = false, open_ = {}, ofl = "all", KEYS = [];

async function loadOrders() {
  try {
    const res = await fetch("/api/account/orders");
    const j = await res.json().catch(() => ({}));
    if (!res.ok || !j.ok) throw 0;
    ORDERS = j.orders || [];
  } catch (e) { ORDERS = []; ORD_ERR = true; }
  drawStats(); drawOrders(); drawReceipts(); drawDownloads();
}

function drawStats() {
  const paid = ORDERS.filter((o) => isPaid(o.status));
  $("#stOrders").textContent = ORDERS.length.toLocaleString();
  let usd = 0, pkr = 0;
  paid.forEach((o) => { if (o.currency === "PKR") pkr += Number(o.totalPkr || 0); else usd += Number(o.totalUsd || 0); });
  const parts = [];
  if (usd > 0) parts.push("$" + usd.toLocaleString(undefined, { maximumFractionDigits: 2 }));
  if (pkr > 0) parts.push("\u20a8 " + Math.round(pkr).toLocaleString());
  $("#stSpent").textContent = parts.join(" \u00b7 ") || "\u2013";
  let keys = 0;
  ORDERS.forEach((o) => (o.issuedKeys || []).forEach((k) => { if (keyText(k)) keys++; }));
  $("#stKeys").textContent = keys.toLocaleString();
  $("#stSince").textContent = USER.since ? fmtMonth(USER.since) : "\u2013";
}

function drawOrders() {
  const box = $("#olist");
  if (ORD_ERR) { box.innerHTML = '<p class="none">Could not load orders. Refresh the page to try again.</p>'; $("#sum").innerHTML = ""; $("#filt").innerHTML = ""; return; }
  const paid = ORDERS.filter(isPaid).length, pending = ORDERS.filter(isPending).length, problem = ORDERS.filter(isProblem).length;
  const S = [["all", "All orders", ORDERS.length, "#8fa3cf"], ["paid", "Paid / delivered", paid, "#3ddc97"], ["pending", "Pending", pending, "#ffb84d"], ["problem", "Cancelled / refunded", problem, "#ff7b92"]];
  $("#sum").innerHTML = S.slice(1).map((x) => '<button data-f="' + x[0] + '" aria-pressed="' + (ofl === x[0]) + '"><b>' + x[2] + "</b><span><i style=\"background:" + x[3] + '"></i>' + x[1] + "</span></button>").join("");
  $("#filt").innerHTML = S.map((x) => '<button data-f="' + x[0] + '" aria-pressed="' + (ofl === x[0]) + '">' + x[1] + "</button>").join("");
  const L = ORDERS.filter((o) => ofl === "all" || (ofl === "paid" && isPaid(o.status)) || (ofl === "pending" && isPending(o.status)) || (ofl === "problem" && isProblem(o.status)));
  box.innerHTML = L.length ? L.map((o) => {
    const dv = isPaid(o.status), pr = isProblem(o.status), open = !!open_[o.orderId];
    const trk = '<div class="trk"><div class="s on">Purchased</div><div class="l' + (dv ? " on" : "") + '"></div><div class="s' + (dv ? " on" : "") + '">Delivered</div>' + (pr ? '<div class="l on"></div><div class="s bad">Issue</div>' : "") + "</div>";
    const keys = (o.issuedKeys || []).map((k) => "<code>" + esc(keyText(k)) + "</code>").join(" ");
    const det = open ? '<div class="more"><div><span>Order number</span><b>' + esc(o.orderId) + "</b></div><div><span>Placed</span><b>" + esc(fmtDay(o.createdAt)) + "</b></div><div><span>Payment</span><b>" + esc(o.paymentRail || o.manualChannel || "\u2013") + "</b></div><div><span>Status note</span><b>" + esc(o.statusDetail || "\u2013") + "</b></div></div>" : "";
    return '<div class="ord"><div class="oh"><div class="ic"><svg viewBox="0 0 24 24"><path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/></svg></div>' +
      '<div class="tx"><b>' + esc(o.orderId) + "</b><span>" + esc(fmtDay(o.createdAt)) + " \u00b7 " + itemsText(o) + "</span></div>" +
      '<div style="text-align:right"><div class="amt">' + moneyOf(o) + '</div><div style="margin-top:4px">' + statusTag(o.status) + "</div></div></div>" +
      trk +
      (keys ? '<div class="keys">License keys: ' + keys + "</div>" : "") +
      det +
      '<div class="oa"><button class="btn sm" data-act="more" data-id="' + esc(o.orderId) + '">' + (open ? "Hide details" : "Details") + "</button>" +
      (isPending(o.status) ? '<span class="note">Waiting for payment confirmation.</span>' : "") + "</div></div>";
  }).join("") : '<p class="none">No orders in this view yet. <a href="/">Browse the store</a> \u2014 orders placed with this account will appear here automatically.</p>';
  $$("#olist [data-act]").forEach((b) => b.onclick = () => { open_[b.dataset.id] = !open_[b.dataset.id]; drawOrders(); });
  $$("[data-f]").forEach((b) => b.onclick = () => { ofl = b.dataset.f; drawOrders(); });
}

function drawReceipts() {
  const tb = $("#rlist");
  if (ORD_ERR) { tb.innerHTML = '<tr><td colspan="4" class="none">Could not load receipts.</td></tr>'; return; }
  if (!ORDERS.length) { tb.innerHTML = '<tr><td colspan="4" class="none">No payments yet. Receipts appear here after your first order.</td></tr>'; return; }
  tb.innerHTML = ORDERS.map((o) => "<tr><td>" + esc(fmtDay(o.createdAt)) + "</td><td>" + esc(o.orderId) + "</td><td>" + moneyOf(o) + "</td><td>" + statusTag(o.status) + "</td></tr>").join("");
}

function drawDownloads() {
  const box = $("#dl");
  KEYS = [];
  if (ORD_ERR) { box.innerHTML = '<p class="none">Could not load downloads.</p>'; return; }
  const rows = [];
  ORDERS.filter((o) => (o.issuedKeys || []).some((k) => keyText(k))).forEach((o) => {
    const chips = (o.issuedKeys || []).map((k) => keyText(k)).filter(Boolean);
    chips.forEach((k) => KEYS.push(k));
    const base = KEYS.length - chips.length;
    rows.push('<div class="row"><div class="ic"><svg viewBox="0 0 24 24"><path d="M12 4v11M7 11l5 5 5-5M5 20h14"/></svg></div>' +
      '<div class="tx"><b>' + itemsText(o) + '</b><span>' + esc(o.orderId) + " \u00b7 " + esc(fmtDay(o.createdAt)) + " \u00b7 " + esc(String(o.status || "")) + "</span>" +
      '<div class="keys">' + chips.map((k, i) => "<code>" + esc(k) + '</code> <button class="btn sm" data-copy="' + (base + i) + '">Copy</button>').join(" ") + "</div></div></div>");
  });
  const noKeys = ORDERS.filter((o) => !isProblem(o.status) && !(o.issuedKeys || []).some((k) => keyText(k)));
  rows.push(noKeys.length ? '<p class="hint" style="margin-top:14px">' + (noKeys.length === 1 ? "1 order is waiting for payment confirmation" : noKeys.length + " orders are waiting for payment confirmation") + " \u2014 keys appear here automatically once they are issued.</p>" : "");
  box.innerHTML = rows.length ? rows.join("") : '<p class="none">Nothing to download yet. License keys appear here automatically after payment is confirmed.</p>';
  $$("[data-copy]").forEach((b) => b.onclick = async () => {
    try { await navigator.clipboard.writeText(KEYS[+b.dataset.copy]); toast("License key copied."); }
    catch (e) { toast("Copy failed \u2014 select the key and copy manually."); }
  });
}
loadOrders();

/* ---------- sessions + sign out ---------- */
async function loadSessions() {
  const box = $("#sess");
  try {
    const res = await fetch("/api/account/sessions");
    const j = await res.json().catch(() => ({}));
    if (!res.ok || !j.ok) throw 0;
    if (!(j.sessions || []).length) { box.innerHTML = '<p class="none">No sessions found.</p>'; return; }
    box.innerHTML = j.sessions.map((s) =>
      '<div class="row"><div class="tx"><b>' + (s.current ? "This device" : "Other device") + " #" + esc(s.tokenSuffix) + "</b><span>Signed in " + esc(fmtStamp(s.createdAt)) + "</span></div>" +
      (s.current ? '<span class="tag ok">Active</span>' : '<span class="tag off">Session</span>') + "</div>"
    ).join("");
  } catch (e) {
    box.innerHTML = '<p class="none">Could not load sessions.</p>';
  }
}
loadSessions();
$("#all").onclick = async () => {
  try { const r = await fetch("/api/account/sessions/revoke-others", { method: "POST" }); if (!r.ok) throw 0; toast("Other devices signed out."); loadSessions(); }
  catch (e) { toast("Could not sign out other devices."); }
};

async function doSignout() {
  toast("Signing you out\u2026");
  await fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
  try {
    const [{ initializeApp }, { getAuth, signOut }] = await Promise.all([
      import("https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js"),
      import("https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js")
    ]);
    const app = initializeApp({ apiKey: API_KEY, authDomain: "spry-function-g6shk.firebaseapp.com", projectId: "spry-function-g6shk" });
    await signOut(getAuth(app));
  } catch (e) {}
  location.href = "/";
}
$("#out").onclick = doSignout;
$("#out2").onclick = doSignout;

/* ---------- change password (email accounts only) ---------- */
const isEmailAccount = String(USER.provider || "password") === "password" || !USER.provider;
$("#pwsub").textContent = isEmailAccount
  ? "Use at least 6 characters. Longer is safer."
  : "You sign in with " + providerLabel(USER.provider) + ", so your password is managed by that provider.";
if (!isEmailAccount) { ["#cur", "#n1", "#n2"].forEach((s) => { $(s).disabled = true; }); $("#pwbtn").disabled = true; }

$("#pw").addEventListener("submit", async (e) => {
  e.preventDefault();
  const m = $("#pwm");
  const show = (t, bad) => { m.textContent = t; m.style.color = bad ? "var(--bad)" : "var(--muted)"; };
  if (!isEmailAccount) return show("Password changes are managed by " + providerLabel(USER.provider) + ".", true);
  if (!$("#cur").value) return show("Enter your current password.", true);
  if ($("#n1").value.length < 6) return show("Your new password needs at least 6 characters.", true);
  if ($("#n1").value !== $("#n2").value) return show("The new passwords don\u2019t match.", true);
  const btn = $("#pwbtn"); btn.disabled = true;
  try {
    const [{ initializeApp, getAuth }, { EmailAuthProvider, reauthenticateWithCredential, updatePassword }] = await Promise.all([
      import("https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js"),
      import("https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js")
    ]);
    const app = initializeApp({ apiKey: API_KEY, authDomain: "spry-function-g6shk.firebaseapp.com", projectId: "spry-function-g6shk" });
    const cu = getAuth(app).currentUser;
    if (!cu || (cu.email || "").toLowerCase() !== String(USER.email || "").toLowerCase()) {
      return show("For security, sign in once on this device first: open playbeat.digital/login, then come back and try again.", true);
    }
    await reauthenticateWithCredential(cu, EmailAuthProvider.credential(cu.email, $("#cur").value));
    await updatePassword(cu, $("#n1").value);
    e.target.reset();
    toast("Password updated.");
  } catch (err) {
    const c = String((err && (err.code || err.message)) || "");
    if (c.includes("wrong-password") || c.includes("invalid-credential")) show("The current password is not correct.", true);
    else if (c.includes("weak-password")) show("That password is too weak \u2014 use at least 6 characters.", true);
    else if (c.includes("too-many-requests")) show("Too many attempts. Please wait a minute and try again.", true);
    else if (c.includes("requires-recent-login")) show("For security, sign in once on this device first: open playbeat.digital/login, then come back and try again.", true);
    else show(err && err.message ? err.message : "Could not update the password.", true);
  } finally { btn.disabled = false; }
});

go();
