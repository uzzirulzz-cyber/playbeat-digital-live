#!/usr/bin/env python3
"""Build a LOCAL TEST copy of the new account page:
- injects a clearly-marked QA user fixture for __ACCOUNT_USER__
- stubs window.fetch with canned API responses (local only, never deployed)
Serves from pbwork/tmp with the logo asset alongside."""
import io, json, re, shutil

PAGE = "/home/z/my-project/pbwork/account-page-new.html"
OUT = "/home/z/my-project/pbwork/tmp/account-test.html"
TMP = "/home/z/my-project/pbwork/tmp"

src = io.open(PAGE, encoding="utf-8").read()

qa_user = {
    "uid": "qa-uid-local-only",
    "email": "qa.user@playbeat.digital",
    "displayName": "QA Tester",
    "photoUrl": "",
    "phoneNumber": "",
    "phone": "+1 555 000 0000",
    "provider": "password",
    "emailVerified": True,
    "company": "Studio North",
    "role": "Producer",
    "timezone": "UTC+05:00 Pakistan",
    "bio": "Local render test fixture.",
    "prefs": {"orderUpdates": True, "productNews": False, "securityAlerts": True},
    "since": "2024-03-14T09:00:00.000Z"
}
src = src.replace("__ACCOUNT_USER__", json.dumps(qa_user), 1)
src = src.replace("__API_KEY__", "TEST-KEY-LOCAL", 1)

stub = """<script>
/* LOCAL TEST ONLY: fetch stub with canned responses (never deployed) */
(function(){
  const ORDERS = { ok:true, orders:[
    {orderId:"PB-TEST-001", createdAt:"2026-11-20T10:24:00Z", updatedAt:"2026-11-21T10:24:00Z", status:"DELIVERED",
     statusDetail:"", paymentRail:"USDT", manualChannel:"", currency:"USD", totalUsd:59, totalPkr:0,
     items:[{name:"Mixing Template Pro", qty:1}], issuedKeys:["PB-MTP-4F9A-2C71"]},
    {orderId:"PB-TEST-002", createdAt:"2026-11-25T18:03:00Z", updatedAt:"", status:"PENDING_PAYMENT",
     statusDetail:"Awaiting USDT confirmation", paymentRail:"USDT", manualChannel:"", currency:"PKR", totalUsd:0, totalPkr:8500,
     items:[{name:"Vocal Preset Bundle", qty:1}], issuedKeys:[]}
  ]};
  const SESS = { ok:true, sessions:[
    {tokenSuffix:"a1b2c3", createdAt:"2026-11-28T08:00:00Z", current:true},
    {tokenSuffix:"d4e5f6", createdAt:"2026-11-20T12:00:00Z", current:false}
  ]};
  const jres = (o) => Promise.resolve(new Response(JSON.stringify(o), { headers: { "Content-Type": "application/json" } }));
  const orig = window.fetch.bind(window);
  window.fetch = function(input, init){
    const u = String(input && input.url ? input.url : input);
    if (u.indexOf("/api/account/orders") !== -1) return jres(ORDERS);
    if (u.indexOf("/api/account/sessions/revoke-others") !== -1) return jres({ ok:true });
    if (u.indexOf("/api/account/sessions") !== -1) return jres(SESS);
    if (u.indexOf("/api/account/notifications") !== -1) return jres({ ok:true, prefs:{} });
    if (u.indexOf("/api/account/profile") !== -1) return jres({ ok:true, user:{} });
    if (u.indexOf("/api/auth/logout") !== -1) return jres({ ok:true });
    return orig(input, init);
  };
})();
</script>
"""
# insert stub before the main script (the stub handles all /api calls the page makes)
src = src.replace("<script>\nconst USER =", stub + "<script>\nconst USER =", 1)

io.open(OUT, "w", encoding="utf-8").write(src)
shutil.copy("/home/z/my-project/pbwork/dist/account-logo.png", TMP + "/account-logo.png")
print("test file written:", OUT, len(src), "chars")
