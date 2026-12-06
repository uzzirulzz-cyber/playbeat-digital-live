#!/usr/bin/env python3
"""Worker upgrade 2026-12-06 (owner instruction, all on playbeat.digital only):
1. Rapid Gateway -> DEFAULT rail + LIVE mode (storeConfig + readiness).
2. PayPal demo/testing -> REMOVED (410) incl. /api/rapid/test-auth + simulate-webhook.
3. REAL Rapid Gateway LIVE integration: POST /api/rapid/create-session,
   GET /api/rapid/session-status/{id}, POST /api/webhooks/rapid (HMAC X-RG-Signature).
   API base https://secure.rapid-gateway.com/v1/payments per RapidGateway docs
   (Bearer RG secret, Idempotency-Key, amount PKR major units, checkout_url).
4. Customer sign-up REQUIRED to checkout: /api/orders/manual and
   /api/rapid/create-session require a pb_auth session cookie (or Firebase
   Bearer idToken; /api/orders/manual also accepts an admin session).
5. Storefront checkout gate UI injected worker-side (HTMLRewriter) + served
   from /api/checkout-gate.js: hides the PayPal tab, blocks /api/paypal/*,
   and gates the checkout modal behind Google sign-in (Firebase popup,
   same project as /login) with email/phone fallback.

Base file: pbwork/worker.final.js (the live deploy source, 5964 lines).
Backup: worker.final.js.bak-1206b before patching. Idempotent-ish: every
replacement is exact-match anchored; a second run aborts on missing anchors.
"""
import json
import re
import shutil
import sys

SRC = "/home/z/my-project/pbwork/worker.final.js"
BAK = "/home/z/my-project/pbwork/worker.final.js.bak-1206b"

src = open(SRC, encoding="utf-8").read()
applied = []


def rep(name, old, new, count=1):
    global src
    n = src.count(old)
    if n != count:
        print(f"FAIL [{name}]: anchor found {n}x (expected {count}); aborting, nothing written")
        sys.exit(1)
    src = src.replace(old, new)
    applied.append(name)


# ── P1: storeConfig — Rapid default + LIVE, PayPal removed ──────────────────
rep("storeConfig rapid/live", """    defaultRail: "manual",
    paypal: { enabled: false, clientId: "", environment: "sandbox" },
    rapid: {
      enabled: false,
      merchantId: "1367",
      environment: "TEST",
      sdkUrl: "https://secure.rapid-gateway.com/sdk/v1/rapidpay.js"
    },""", """    defaultRail: "rapid",
    paypal: { enabled: false, clientId: "", environment: "removed", note: "PayPal demo/testing checkout removed 2026-12-06 (owner instruction). Rapid Gateway (LIVE) is the default rail; Manual rails remain fully functional." },
    rapid: {
      enabled: true,
      merchantId: rapidMerchantId(null),
      environment: "LIVE",
      sdkUrl: "https://secure.rapid-gateway.com/sdk/v1/rapidpay.js"
    },""")

# ── P2: readiness — Rapid LIVE + configured-detection, PayPal removed ──────
rep("readiness signature", "function readiness() {", "function readiness(env) {")
rep("readiness rapid/paypal", """    paypal: { configured: false, environment: "sandbox", baseUrl: "https://api-m.sandbox.paypal.com" },
    rapidGateway: {
      configured: false,
      merchantId: "1367",
      environment: "TEST",
      baseUrl: "https://secure.rapid-gateway.com",
      signingSaltConfigured: false
    },""", """    paypal: { configured: false, environment: "removed", note: "PayPal demo/testing removed 2026-12-06 (owner instruction)." },
    rapidGateway: {
      configured: !!rapidSecretKey(env),
      merchantId: rapidMerchantId(env),
      environment: "LIVE",
      baseUrl: "https://secure.rapid-gateway.com",
      signingSaltConfigured: !!rapidWebhookSecret(env)
    },""")
rep("readiness caller", "json({ readiness: readiness(), syncStatus: lastSyncStatus(diagState), webhookLogs: [] });",
    "json({ readiness: readiness(env), syncStatus: lastSyncStatus(diagState), webhookLogs: [] });")

# ── P3: helpers before storeConfig ─────────────────────────────────────────
rep("helpers insert", "function storeConfig() {", r"""function rapidSecretKey(env) {
  return String((env && (env.RAPID_SECRET_KEY || env.RAPID_CLIENT_SECRET)) || "").trim();
}
__name(rapidSecretKey, "rapidSecretKey");
function rapidWebhookSecret(env) {
  return String((env && (env.RAPID_WEBHOOK_SECRET || env.RAPID_SIGNING_SALT)) || "").trim();
}
__name(rapidWebhookSecret, "rapidWebhookSecret");
function rapidMerchantId(env) {
  return String((env && env.RAPID_MERCHANT_ID) || "1367").trim();
}
__name(rapidMerchantId, "rapidMerchantId");
async function requireCheckoutCustomer(env, request) {
  const sess = await getAuthSession(env, request);
  if (sess && sess.user && (sess.user.uid || sess.user.email)) {
    return { ok: true, user: sess.user, via: "session" };
  }
  const h = request.headers.get("Authorization") || "";
  const m = /^Bearer\s+(.+)$/i.exec(h);
  if (m) {
    const lookup = await firebaseLookup(env, m[1].trim());
    if (lookup.user) {
      return { ok: true, user: authPublicUser(lookup.user), via: "firebase-bearer" };
    }
  }
  return {
    ok: false,
    code: "SIGNIN_REQUIRED",
    error: "Customer sign-in required to checkout. Create your free account at https://playbeat.digital/login (Google, email or phone) \u2014 30 seconds."
  };
}
__name(requireCheckoutCustomer, "requireCheckoutCustomer");
async function hmacSha256Hex(secret, message) {
  const enc = new TextEncoder();
  const key = await crypto.subtle.importKey("raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, enc.encode(message));
  return [...new Uint8Array(sig)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
__name(hmacSha256Hex, "hmacSha256Hex");
function storeConfig() {""")

# ── P4: /api/orders/manual — sign-in REQUIRED (customer session or admin) ──
rep("manual order auth", """        const body = await readBody(request);
        const pbAuthSess = await getAuthSession(env, request);
        if (pbAuthSess && pbAuthSess.user && pbAuthSess.user.uid) {
          if (!body.customerUid) body.customerUid = pbAuthSess.user.uid;
          if (!body.customerEmail && pbAuthSess.user.email) body.customerEmail = pbAuthSess.user.email;
        }""", """        const body = await readBody(request);
        const adminManual = await verifyAdminToken(env, bearerToken(request));
        const cust = await requireCheckoutCustomer(env, request);
        if (!cust.ok && !adminManual) {
          return json({ error: cust.error, code: cust.code }, 401);
        }
        if (cust.ok) {
          body.customerUid = String(cust.user.uid || "") || body.customerUid;
          if (cust.user.email) body.customerEmail = cust.user.email;
        }""")

# ── P5: PayPal removed + REAL Rapid LIVE integration + webhook ─────────────
rep("paypal/rapid/webhooks block", """      if (path.startsWith("/api/paypal/")) {
        return notConfigured("PayPal client credentials are not configured on this deployment. Use the Manual payment rail or add PAYPAL_CLIENT_ID/PAYPAL_CLIENT_SECRET secrets.");
      }
      if (path.startsWith("/api/rapid/")) {
        return notConfigured("Rapid Gateway credentials are not configured on this deployment. Use the Manual payment rail or add RAPID_MERCHANT_ID/RAPID_CLIENT_ID/RAPID_CLIENT_SECRET secrets.");
      }
      if (path.startsWith("/api/webhooks/")) {
        return json({ ok: false, error: "Webhook signing salt is not configured on this deployment." }, 401);
      }""", """      if (path.startsWith("/api/paypal/")) {
        return json(
          {
            ok: false,
            code: "PAYPAL_REMOVED",
            error: "PayPal demo/testing checkout removed 2026-12-06 (owner instruction). Rapid Gateway (LIVE) is the default rail; Manual rails (Easypaisa, JazzCash, Bank/IBAN, USDT TRC-20) remain fully functional."
          },
          410
        );
      }
      if (path === "/api/rapid/test-auth" || path === "/api/rapid/simulate-webhook") {
        return json(
          {
            ok: false,
            code: "RAPID_TEST_REMOVED",
            error: "Rapid Gateway testing/demo endpoints removed 2026-12-06 (owner instruction). Rapid Gateway runs in LIVE mode only."
          },
          410
        );
      }
      if (path === "/api/rapid/create-session" && method === "POST") {
        const cust = await requireCheckoutCustomer(env, request);
        if (!cust.ok) {
          return json({ error: cust.error, code: cust.code }, 401);
        }
        const rgKey = rapidSecretKey(env);
        if (!rgKey) {
          return json(
            {
              ok: false,
              code: "RAPID_NOT_CONFIGURED",
              error: "Rapid Gateway is the default LIVE rail, but the live API key is not configured on this deployment yet. Owner: add the RAPID_SECRET_KEY worker secret (Rapid Gateway merchant portal > API keys). Meanwhile checkout works on the Manual rail (Easypaisa, JazzCash, Bank/IBAN, USDT TRC-20)."
            },
            503
          );
        }
        const body = await readBody(request);
        const state = await loadState(env);
        let rgCart;
        try {
          rgCart = computeAuthoritativeCart(state, body.items);
        } catch (err) {
          return json({ error: err instanceof Error ? err.message : "Failed to create Rapid Gateway order." }, 400);
        }
        const rgNow = (/* @__PURE__ */ new Date()).toISOString();
        const rgOrderId = `PB-${Date.now().toString().slice(-6)}-${Math.random().toString(36).slice(2, 5).toUpperCase()}`;
        const rgOrder = {
          orderId: rgOrderId,
          createdAt: rgNow,
          updatedAt: rgNow,
          customerEmail: String(cust.user.email || "").trim(),
          customerMobile: String(body.customerMobile || "").trim(),
          customerUid: String(cust.user.uid || "").trim(),
          paymentRail: "rapid",
          rapidEnvironment: "LIVE",
          rapidMerchantId: rapidMerchantId(env),
          currency: "PKR",
          totalUsd: rgCart.totalUsd,
          totalPkr: rgCart.totalPkr,
          status: "AWAITING_PAYMENT",
          statusDetail: "Rapid Gateway (LIVE) checkout session created. Pay on the Rapid Gateway page (Easypaisa / JazzCash / card / bank / Raast) \u2014 keys dispatch on confirmation.",
          items: rgCart.items,
          issuedKeys: []
        };
        let rgRes;
        let rgData = {};
        try {
          rgRes = await fetch("https://secure.rapid-gateway.com/v1/payments", {
            method: "POST",
            headers: {
              "Authorization": "Bearer " + rgKey,
              "Content-Type": "application/json",
              "Idempotency-Key": rgOrderId
            },
            body: JSON.stringify({
              amount: Math.round(rgCart.totalPkr),
              currency: "PKR",
              methods: ["easypaisa", "jazzcash", "card", "bank", "raast"],
              customer: Object.assign(
                { email: rgOrder.customerEmail },
                rgOrder.customerMobile ? { phone: rgOrder.customerMobile } : {}
              ),
              return_url: "https://playbeat.digital/account",
              webhook_url: "https://playbeat.digital/api/webhooks/rapid"
            })
          });
          rgData = await rgRes.json().catch(() => ({}));
        } catch (err) {
          return json(
            { ok: false, code: "RAPID_UNREACHABLE", error: "Rapid Gateway (LIVE) unreachable: " + (err && err.message ? err.message : "network error") },
            502
          );
        }
        if (!rgRes.ok) {
          return json(
            {
              ok: false,
              code: "RAPID_REJECTED",
              error: "Rapid Gateway (LIVE) rejected the session: " + String((rgData && (rgData.error?.message || rgData.message || rgData.error)) || "HTTP " + rgRes.status)
            },
            502
          );
        }
        rgOrder.rapidSessionId = String(rgData.id || (rgData.checkout_session && rgData.checkout_session.id) || "");
        rgOrder.rapidCheckoutUrl = String(rgData.checkout_url || (rgData.checkout_session && rgData.checkout_session.url) || "");
        const rgDataStore = await loadOrdersData(env);
        rgDataStore.orders.unshift(rgOrder);
        await saveOrdersData(env, rgDataStore);
        return json({ order: rgOrder, checkoutUrl: rgOrder.rapidCheckoutUrl, sessionId: rgOrder.rapidSessionId }, 201);
      }
      if (path.startsWith("/api/rapid/session-status/") && method === "GET") {
        const cust = await requireCheckoutCustomer(env, request);
        const adminRapid = cust.ok ? false : await verifyAdminToken(env, bearerToken(request));
        if (!cust.ok && !adminRapid) {
          return json({ error: cust.error, code: cust.code }, 401);
        }
        const sessionId = decodeURIComponent(path.slice("/api/rapid/session-status/".length));
        const rgKey = rapidSecretKey(env);
        if (!rgKey) {
          return json({ ok: false, code: "RAPID_NOT_CONFIGURED", error: "Rapid Gateway live API key not configured (RAPID_SECRET_KEY worker secret)." }, 503);
        }
        const stData = await loadOrdersData(env);
        const stIdx = stData.orders.findIndex((o) => o.rapidSessionId === sessionId);
        if (stIdx < 0) {
          return json({ error: `Rapid session ${sessionId} not found.` }, 404);
        }
        let rgStatus = "";
        try {
          const stRes = await fetch("https://secure.rapid-gateway.com/v1/payments/" + encodeURIComponent(sessionId), {
            headers: { "Authorization": "Bearer " + rgKey }
          });
          const stBody = await stRes.json().catch(() => ({}));
          if (stRes.ok) {
            rgStatus = String(stBody.status || stBody.state || (stBody.payment && stBody.payment.status) || "");
          } else if (stData.orders[stIdx].status !== "PAID_FULFILLED") {
            return json(
              {
                ok: false,
                code: "RAPID_STATUS_FAILED",
                error: "Rapid Gateway status check failed: " + String((stBody && (stBody.error?.message || stBody.message)) || "HTTP " + stRes.status)
              },
              502
            );
          }
        } catch (err) {
          return json(
            { ok: false, code: "RAPID_UNREACHABLE", error: "Rapid Gateway unreachable: " + (err && err.message ? err.message : "network error") },
            502
          );
        }
        const st = rgStatus.toLowerCase();
        if (stData.orders[stIdx].status !== "PAID_FULFILLED" && (st.includes("succeed") || st.includes("paid") || st.includes("complete") || st.includes("settle"))) {
          stData.orders[stIdx].status = "PAID_FULFILLED";
          stData.orders[stIdx].statusDetail = `Rapid Gateway (LIVE) confirmed payment ${sessionId}. Keys issued.`;
          stData.orders[stIdx] = fulfillOrderKeys(stData.orders[stIdx]);
          await saveOrdersData(env, stData);
        } else if (st.includes("fail") || st.includes("cancel") || st.includes("expire")) {
          stData.orders[stIdx].status = "FAILED";
          stData.orders[stIdx].statusDetail = `Rapid Gateway reported ${rgStatus || "failure"} for session ${sessionId}.`;
          await saveOrdersData(env, stData);
        }
        return json({ order: stData.orders[stIdx], gatewayStatus: rgStatus || stData.orders[stIdx].status });
      }
      if (path === "/api/webhooks/rapid" && method === "POST") {
        const raw = await request.text();
        const secret = rapidWebhookSecret(env);
        const sig = String(request.headers.get("X-RG-Signature") || request.headers.get("x-rg-signature") || "").replace(/^sha256=/i, "").toLowerCase();
        if (!secret) {
          return json({ ok: false, error: "Webhook signing secret not configured (RAPID_WEBHOOK_SECRET). Refusing to process unsigned webhooks." }, 401);
        }
        const expected = await hmacSha256Hex(secret, raw);
        if (!sig || sig.length !== expected.length || [...sig].some((ch, i) => ch !== expected[i])) {
          return json({ ok: false, error: "Invalid webhook signature." }, 401);
        }
        let event = {};
        try {
          event = JSON.parse(raw);
        } catch {
          return json({ ok: false, error: "Invalid JSON body." }, 400);
        }
        const pid = String((event && ((event.data && (event.data.id || event.data.payment_id)) || event.payment_id || event.id)) || "");
        const etype = String((event && event.type) || "");
        if (pid && (etype === "payment.succeeded" || etype === "payment.completed" || etype === "payment.paid")) {
          const whData = await loadOrdersData(env);
          const whIdx = whData.orders.findIndex((o) => o.rapidSessionId === pid);
          if (whIdx >= 0 && whData.orders[whIdx].status !== "PAID_FULFILLED") {
            whData.orders[whIdx].status = "PAID_FULFILLED";
            whData.orders[whIdx].statusDetail = `Rapid Gateway (LIVE) webhook confirmed payment ${pid}. Keys issued.`;
            whData.orders[whIdx] = fulfillOrderKeys(whData.orders[whIdx]);
            await saveOrdersData(env, whData);
          }
          return json({ ok: true, received: etype, payment: pid });
        }
        return json({ ok: true, received: etype || "ignored" });
      }
      if (path.startsWith("/api/webhooks/")) {
        return json({ ok: false, error: "Webhook signing salt is not configured on this deployment." }, 401);
      }""")

# ── P6: checkout gate JS asset route (served worker-side; no asset change) ──
GATE_JS = open("/home/z/my-project/scripts/checkout_gate_1206.js", encoding="utf-8").read()
GATE_ROUTE = """      if (path === "/api/checkout-gate.js" && method === "GET") {
        return new Response(CHECKOUT_GATE_JS, {
          headers: {
            "Content-Type": "application/javascript; charset=utf-8",
            "Cache-Control": "public, max-age=300",
            "X-Robots-Tag": "noindex"
          }
        });
      }
      if (path === "/api/admin/login" && method === "POST") {"""
rep("gate js route", """      if (path === "/api/admin/login" && method === "POST") {""", GATE_ROUTE)

# gate JS constant + injection html
gate_js_const = "var CHECKOUT_GATE_JS = " + json.dumps(GATE_JS) + ";\n"
rep("gate const + chip html", 'var SIGNIN_CHIP_HTML = ',
    gate_js_const + 'var PB_CHECKOUT_GATE_HTML = \'<style id="pb-paypal-removal-css">div[role=tablist].grid-cols-3{grid-template-columns:repeat(2,minmax(0,1fr))!important}div[role=tablist].grid-cols-3>button:nth-child(2){display:none!important}</style><script id="pb-checkout-gate" defer src="/api/checkout-gate.js"></script>\';\nvar SIGNIN_CHIP_HTML = ')
rep("body injection", """        element(body) {
          body.append(SIGNIN_CHIP_HTML, { html: true });
        }""", """        element(body) {
          body.append(SIGNIN_CHIP_HTML, { html: true });
          body.append(PB_CHECKOUT_GATE_HTML, { html: true });
        }""")

import json as _json  # noqa

shutil.copyfile(SRC, BAK)
open(SRC, "w", encoding="utf-8").write(src)
print("backup ->", BAK)
for a in applied:
    print("patched:", a)
print("OK — wrote", SRC, f"({len(src)} bytes)")
