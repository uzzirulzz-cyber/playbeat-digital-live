#!/usr/bin/env python3
"""One-shot live verification with verbose failure diagnostics.
Same lifecycle as verify_account_live.py but prints raw curl output (token-masked)
when a step fails, so the failure point is unambiguous."""
import json, re, secrets, subprocess, sys, time

BASE = "https://www.playbeat.digital"
QA_EMAIL = "qa.page." + str(int(time.time())) + "@playbeat.digital"
QA_PASS = "Qa-" + secrets.token_urlsafe(18)

def mask(s, *keys):
    out = s
    for k in keys:
        if k and k in out:
            out = out.replace(k, "<masked>")
    return out

def curl_i(args):
    r = subprocess.run(["curl", "-s", "-i", "--max-time", "30"] + args, capture_output=True, text=True)
    headers, sep, body = r.stdout.partition("\r\n\r\n")
    if not sep:
        headers, sep, body = r.stdout.partition("\n\n")
    return headers, body, r.stderr

print("== 3. API key ==")
out = subprocess.run(["curl", "-s", "--max-time", "30", BASE + "/login"], capture_output=True, text=True).stdout
KEY = re.search(r'const API_KEY = "([^"]+)"', out).group(1)
print("    key prefix:", KEY[:8] + "...")

idt = None
cookie = None
try:
    print("== 4. signup QA account ==")
    r = subprocess.run(["curl", "-s", "--max-time", "30", "-X", "POST", "-H", "Content-Type: application/json",
              "-d", json.dumps({"email": QA_EMAIL, "password": QA_PASS, "returnSecureToken": True}),
              "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + KEY], capture_output=True, text=True)
    j = json.loads(r.stdout)
    if "idToken" not in j:
        print("    SIGNUP FAILED:", r.stdout[:300]); sys.exit(1)
    idt = j["idToken"]
    print("    created:", QA_EMAIL)

    print("== 5. verify -> session cookie ==")
    headers, body, err = curl_i(["-X", "POST", "-H", "Content-Type: application/json",
                                 "-d", json.dumps({"idToken": idt}), BASE + "/api/auth/verify"])
    for line in headers.splitlines():
        if line.lower().startswith("set-cookie:"):
            cookie = line.split(":", 1)[1].split(";")[0].strip()
    if not cookie:
        print("    RAW HEADERS:\n" + mask(headers, idt))
        print("    RAW BODY:\n" + mask(body, idt))
        print("    CURL STDERR:", err[:200])
        sys.exit(1)
    jb = json.loads(body)
    print("    verify ok:", jb.get("ok"), "| user:", jb["user"]["email"])

    print("== 6. GET /account with session ==")
    html = subprocess.run(["curl", "-s", "--max-time", "30", "-H", "Cookie: " + cookie, BASE + "/account"],
                          capture_output=True, text=True).stdout
    checks = {
        "title": "My account · Playbeat Digital" in html,
        "new template marker (Profile strength)": "Profile strength" in html,
        "receipts section": 'id="receipts"' in html,
        "logo asset ref": "/account-logo.png" in html,
        "no leftover placeholder": "__ACCOUNT_USER__" not in html and "__API_KEY__" not in html,
        "user email injected": QA_EMAIL in html,
        "user provider injected": '"provider":"password"' in html,
        "unverified tag logic shipped": "Email not verified" in html,
    }
    for k, v in checks.items():
        print("   ", "PASS" if v else "FAIL", "-", k)
    if not all(checks.values()):
        print("    page length:", len(html), "| head:", mask(html[:200], QA_EMAIL))
        sys.exit(1)

    print("== 7. profile persistence ==")
    payload = {"displayName": "QA Page Tester", "phone": "+1 555 010 2030",
               "company": "QA Studio", "role": "Test Engineer",
               "timezone": "UTC+00:00 London", "bio": "Temporary QA profile."}
    headers, body, err = curl_i(["-X", "POST", "-H", "Cookie: " + cookie, "-H", "Content-Type: application/json",
                                 "-d", json.dumps(payload), BASE + "/api/account/profile"])
    j = json.loads(body)
    saved = {k: j.get("user", {}).get(k) for k in payload}
    print("    saved:", json.dumps(saved))
    ok = all(saved[k] == payload[k] for k in payload)
    print("   ", "PASS" if ok else "FAIL", "- persisted + returned")
    html = subprocess.run(["curl", "-s", "--max-time", "30", "-H", "Cookie: " + cookie, BASE + "/account"],
                          capture_output=True, text=True).stdout
    ok2 = ("QA Page Tester" in html) and ("QA Studio" in html) and ("Temporary QA profile." in html)
    print("   ", "PASS" if ok2 else "FAIL", "- /account reflects saved profile")

    print("== 8. orders API (truthful empty) ==")
    r = subprocess.run(["curl", "-s", "--max-time", "30", "-H", "Cookie: " + cookie, BASE + "/api/account/orders"],
                       capture_output=True, text=True)
    jo = json.loads(r.stdout)
    print("    ok:", jo.get("ok"), "| orders:", len(jo.get("orders", [])), "(0 = truthful: QA account has no purchases)")
finally:
    print("== cleanup ==")
    if cookie:
        r = subprocess.run(["curl", "-s", "-X", "POST", "-H", "Cookie: " + cookie, BASE + "/api/auth/logout"],
                           capture_output=True, text=True)
        print("    logout:", r.stdout.strip()[:40])
    if not idt:
        r = subprocess.run(["curl", "-s", "--max-time", "30", "-X", "POST", "-H", "Content-Type: application/json",
                  "-d", json.dumps({"email": QA_EMAIL, "password": QA_PASS, "returnSecureToken": True}),
                  "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=" + KEY],
                  capture_output=True, text=True)
        try:
            idt = json.loads(r.stdout).get("idToken")
        except Exception:
            idt = None
    if idt:
        r = subprocess.run(["curl", "-s", "--max-time", "30", "-X", "POST", "-H", "Content-Type: application/json",
                  "-d", json.dumps({"idToken": idt, "delete": True}),
                  "https://identitytoolkit.googleapis.com/v1/accounts:update?key=" + KEY],
                  capture_output=True, text=True)
        dj = json.loads(r.stdout) if r.stdout.strip() else {}
        print("    QA user deleted:", "yes" if dj.get("kind") else ("no: " + mask(r.stdout[:150], idt)))
    else:
        print("    QA user NOT deleted - must be reported")

print("== 9. home health ==")
r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", BASE + "/"], capture_output=True, text=True)
print("    /:", r.stdout.strip())
print("DONE")
