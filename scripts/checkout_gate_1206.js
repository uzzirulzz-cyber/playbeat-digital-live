(function () {
  "use strict";
  if (window.__pbCheckoutGateInstalled) return;
  window.__pbCheckoutGateInstalled = true;

  var FB_CONF = {
    apiKey: "AIzaSyAEW-ZMqH67ge2M81R_g6ImUA4LRjWR_5c",
    authDomain: "spry-function-g6shk.firebaseapp.com",
    projectId: "spry-function-g6shk"
  };

  var sessionOk = null;
  var gateEl = null;
  var pendingPayUrl = null;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function removeGate() {
    if (gateEl && gateEl.parentNode) gateEl.parentNode.removeChild(gateEl);
    gateEl = null;
  }

  function gateMsg(t) {
    if (!gateEl) return;
    var m = gateEl.querySelector("#pb-gate-msg");
    if (m) m.textContent = t || "";
  }

  function showGate(reason) {
    if (gateEl) {
      if (reason) {
        var r = gateEl.querySelector("[data-pb-reason]");
        if (r) r.textContent = reason;
      }
      return;
    }
    var ov = document.createElement("div");
    ov.id = "pb-checkout-signin-gate";
    ov.style.cssText = "position:fixed;inset:0;z-index:2147483600;background:rgba(3,10,31,.88);backdrop-filter:blur(5px);display:flex;align-items:center;justify-content:center;padding:20px;font-family:Inter,system-ui,-apple-system,'Segoe UI',sans-serif;";
    ov.innerHTML =
      '<div style="max-width:430px;width:100%;background:linear-gradient(160deg,#0b1638,#071026);border:1px solid #24408a;border-radius:18px;padding:26px 24px;box-shadow:0 24px 60px rgba(0,0,0,.55);color:#e8eefc;text-align:center;">' +
      '<div style="font-size:32px;line-height:1;margin-bottom:12px;">&#128274;</div>' +
      '<h3 style="margin:0 0 8px;font-size:18px;font-weight:700;">Sign in to checkout</h3>' +
      '<p data-pb-reason style="margin:0 0 18px;font-size:13px;color:#9fb2e0;line-height:1.55;">' +
      (reason ? esc(reason) : "Create your free PlayBeat account to place this order. Google is fastest &#8212; 30 seconds.") +
      '</p>' +
      '<button id="pb-gate-google" type="button" style="width:100%;min-height:44px;border:0;border-radius:12px;background:#fff;color:#1f2a4d;font-weight:700;font-size:14px;cursor:pointer;display:inline-flex;align-items:center;justify-content:center;gap:10px;">' +
      '<svg width="18" height="18" viewBox="0 0 48 48"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>' +
      'Continue with Google</button>' +
      '<a id="pb-gate-login" href="/login?next=/" style="display:block;margin-top:12px;font-size:12.5px;color:#7fa7ff;text-decoration:none;">Use email or phone instead</a>' +
      '<button id="pb-gate-dismiss" type="button" style="display:block;margin:14px auto 0;background:none;border:0;color:#5f6f9c;font-size:12px;cursor:pointer;">Back to the store</button>' +
      '<p id="pb-gate-msg" style="margin:10px 0 0;font-size:12px;color:#ff8fa3;min-height:14px;"></p>' +
      '</div>';
    document.body.appendChild(ov);
    gateEl = ov;
    ov.querySelector("#pb-gate-dismiss").addEventListener("click", removeGate);
    ov.querySelector("#pb-gate-google").addEventListener("click", googleSignIn);
  }

  function checkSession(cb) {
    fetch("/api/auth/me", { credentials: "include" })
      .then(function (r) {
        if (!r.ok) throw new Error("no session");
        return r.json();
      })
      .then(function (j) {
        sessionOk = !!(j && j.ok && j.user);
        if (cb) cb(sessionOk);
      })
      .catch(function () {
        sessionOk = false;
        if (cb) cb(false);
      });
  }

  var fbAuthPromise = null;
  function fbAuth() {
    if (!fbAuthPromise) {
      fbAuthPromise = Promise.all([
        import("https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js"),
        import("https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js")
      ]).then(function (mods) {
        var appMod = mods[0], authMod = mods[1];
        var app = appMod.getApps().length ? appMod.getApps()[0] : appMod.initializeApp(FB_CONF);
        return { auth: authMod.getAuth(app), mods: authMod };
      });
    }
    return fbAuthPromise;
  }

  function googleSignIn() {
    gateMsg("");
    fbAuth()
      .then(function (fb) {
        var provider = new fb.mods.GoogleAuthProvider();
        return fb.auth.signInWithPopup(provider);
      })
      .then(function (cred) {
        return cred.user.getIdToken(true);
      })
      .then(function (idToken) {
        return fetch("/api/auth/verify", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          credentials: "include",
          body: JSON.stringify({ idToken: idToken })
        });
      })
      .then(function (r) {
        if (!r.ok) throw new Error("server rejected the sign-in (" + r.status + ")");
        return r.json();
      })
      .then(function (j) {
        if (!j || !j.ok) throw new Error((j && j.error) || "verification failed");
        sessionOk = true;
        removeGate();
      })
      .catch(function (e) {
        var c = String((e && (e.code || e.message)) || "");
        var m =
          c.indexOf("popup-blocked") >= 0 ? "The browser blocked the popup - allow popups for this site and try again."
          : c.indexOf("popup-closed-by-user") >= 0 ? "The sign-in window was closed before finishing."
          : c.indexOf("unauthorized-domain") >= 0 ? "This domain is not authorized in Firebase (Authentication > Settings > Authorized domains)."
          : c.indexOf("operation-not-allowed") >= 0 ? "Google sign-in is not enabled in the Firebase console yet."
          : "Google sign-in failed: " + c;
        gateMsg(m);
      });
  }

  /* ── inject the Rapid Gateway payment-page button into the session panel ── */
  function injectPayButton() {
    if (!pendingPayUrl) return;
    var host = document.getElementById("rp-checkout");
    if (!host) return;
    if (host.querySelector("#pb-rapid-pay-link")) { pendingPayUrl = null; return; }
    var a = document.createElement("a");
    a.id = "pb-rapid-pay-link";
    a.href = pendingPayUrl;
    a.target = "_blank";
    a.rel = "noopener";
    a.textContent = "Open Rapid Gateway payment page (Easypaisa / JazzCash / Card / Bank / Raast) \u2192";
    a.style.cssText = "display:flex;min-height:40px;align-items:center;justify-content:center;gap:8px;margin-top:10px;border-radius:12px;background:linear-gradient(195deg,#f5c542,#d99a19);color:#22160a;font-weight:800;font-size:12.5px;text-decoration:none;padding:0 14px;";
    host.appendChild(a);
    var note = document.createElement("p");
    note.style.cssText = "margin:8px 0 0;font-size:10.5px;color:#8ca3cf;line-height:1.5;";
    note.textContent = "After paying on the gateway page, come back and press \u201cVerify Server Status\u201d - your keys dispatch instantly on confirmation.";
    host.appendChild(note);
    pendingPayUrl = null;
  }

  var payObserver = new MutationObserver(function () {
    injectPayButton();
    if (sessionOk !== true && !gateEl && document.querySelector("div[role=tablist].grid-cols-3")) {
      showGate(null);
    }
  });
  payObserver.observe(document.documentElement, { childList: true, subtree: true });

  checkSession(function (ok) {
    if (!ok && document.querySelector("div[role=tablist].grid-cols-3")) showGate(null);
  });

  /* ── fetch wrapper: block PayPal (removed), capture rapid checkout URL, re-gate on 401 ── */
  var origFetch = window.fetch;
  window.fetch = function (input, init) {
    var url = typeof input === "string" ? input : (input && input.url) || "";
    var pathOnly = url.replace(/^https?:\/\/[^/]+/i, "");
    if (pathOnly.indexOf("/api/paypal/") === 0) {
      return Promise.resolve(
        new Response(
          JSON.stringify({
            ok: false,
            code: "PAYPAL_REMOVED",
            error: "PayPal demo/testing checkout removed 2026-12-06. Rapid Gateway (LIVE) is the default rail; use the Manual tab (Easypaisa, JazzCash, Bank/IBAN, USDT TRC-20)."
          }),
          { status: 410, headers: { "Content-Type": "application/json" } }
        )
      );
    }
    return origFetch.apply(this, arguments).then(function (res) {
      if (res && res.status === 401 &&
          (pathOnly.indexOf("/api/orders/manual") === 0 ||
           pathOnly.indexOf("/api/rapid/create-session") === 0 ||
           pathOnly.indexOf("/api/rapid/session-status/") === 0)) {
        sessionOk = false;
        showGate("Sign-in is required before placing the order. Create your free account below.");
      }
      if (res && res.ok && pathOnly.indexOf("/api/rapid/create-session") === 0) {
        try {
          var clone = res.clone();
          clone.json().then(function (j) {
            var u = j && (j.checkoutUrl || (j.order && j.order.rapidCheckoutUrl));
            if (u) {
              pendingPayUrl = u;
              injectPayButton();
            }
          }).catch(function () {});
        } catch (e) {}
      }
      return res;
    });
  };
})();
