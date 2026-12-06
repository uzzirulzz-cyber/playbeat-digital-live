#!/usr/bin/env python3
"""Live verification of the new /account page on playbeat.digital.
Creates a temporary QA account through the REAL signup flow (Firebase REST),
exchanges the idToken for a worker session cookie, verifies the account page
renders with the new design and persists profile fields, then DELETES the QA
user and clears the session (cleanup runs even on failure). Secrets never printed."""
import json, re, secrets, subprocess, sys, time

BASE = "https://www.playbeat.digital"
QA_EMAIL = "qa.page." + str(int(time.time())) + "@playbeat.digital"
QA_PASS = "Qa-" + secrets.token_urlsafe(18)

def curl(args):
    return subprocess.run(["curl", "-s"] + args, capture_output=True, text=True)

def curl_i(args):
    r = subprocess.run(["curl", "-s", "-i"] + args, capture_output=True, text=True)
    headers, _, body = r.stdout.partition("\r\n\r\n")
    return headers, body

print("== 1. unauthenticated /account must redirect to /login ==")
r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{redirect_url}",
                    BASE + "/account"], capture_output=True, text=True)
print("   ", r.stdout.strip())

print("== 2. login page + logo asset ==")
r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{content_type}",
                    BASE + "/login"], capture_output=True, text=True)
print("    /login:", r.stdout.strip())
r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code} %{content_type}",
                    BASE + "/account-logo.png"], capture_output=True, text=True)
print("    /account-logo.png:", r.stdout.strip())

print("== 3. extract Firebase web API key from /login HTML ==")
out = curl([BASE + "/login"]).stdout
KEY = re.search(r'const API_KEY = "([^"]+)"', out).group(1)
print("    key prefix:", KEY[:8] + "...")

idt = None
cookie = None
try:
    print("== 4. create QA account via Firebase signUp ==")
    r = curl(["-X", "POST", "-H", "Content-Type: application/json",
              "-d", json.dumps({"email": QA_EMAIL, "password": QA_PASS, "returnSecureToken": True}),
              "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + KEY])
    j = json.loads(r.stdout)
    if "idToken" not in j:
        print("    SIGNUP FAILED:", r.stdout[:300]); sys.exit(1)
    idt = j["idToken"]
    print("    created:", QA_EMAIL)

    print("== 5. exchange idToken for worker session ==")
    headers, body = curl_i(["-X", "POST", "-H", "Content-Type: application/json",
                            "-d", json.dumps({"idToken": idt}), BASE + "/api/auth/verify"])
    for line in headers.splitlines():
        if line.lower().startswith("set-cookie:"):
            cookie = line.split(":", 1)[1].split(";")[0].strip()
    assert cookie, "no session cookie. Headers: " + headers[:300]
    jb = json.loads(body)
    print("    verify ok:", jb.get("ok"), "| user:", jb["user"]["email"], "| emailVerified:", jb["user"]["emailVerified"])

    print("== 6. GET /account with session ==")
    html = curl(["-H", "Cookie: " + cookie, BASE + "/account"]).stdout
    checks = {
        "title": "My account · Playbeat Digital" in html,
        "robots noindex": 'name="robots" content="noindex"' in html,
        "new template marker (Profile strength)": "Profile strength" in html,
        "new template marker (Personal details)": "Personal details" in html,
        "receipts section": 'id="receipts"' in html,
        "logo asset ref": "/account-logo.png" in html,
        "no leftover placeholder": "__ACCOUNT_USER__" not in html and "__API_KEY__" not in html,
        "user email injected": QA_EMAIL in html,
        "user provider injected": '"provider":"password"' in html,
        "unverified tag logic shipped": "Email not verified" in html,
    }
    for k, v in checks.items():
        print("   ", "PASS" if v else "FAIL", "-", k)
    assert all(checks.values()), "account page checks failed"

    print("== 7. profile persistence via /api/account/profile ==")
    payload = {"displayName": "QA Page Tester", "phone": "+1 555 010 2030",
               "company": "QA Studio", "role": "Test Engineer",
               "timezone": "UTC+00:00 London", "bio": "Temporary QA profile."}
    r = curl(["-X", "POST", "-H", "Cookie: " + cookie, "-H", "Content-Type: application/json",
              "-d", json.dumps(payload), BASE + "/api/account/profile"])
    j = json.loads(r.stdout)
    saved = {k: j.get("user", {}).get(k) for k in payload}
    print("    saved:", json.dumps(saved))
    ok = all(saved[k] == payload[k] for k in payload)
    print("   ", "PASS" if ok else "FAIL", "- profile fields persisted and returned")
    html = curl(["-H", "Cookie: " + cookie, BASE + "/account"]).stdout
    ok2 = ("QA Page Tester" in html) and ("QA Studio" in html) and ("Temporary QA profile." in html)
    print("   ", "PASS" if ok2 else "FAIL", "- GET /account reflects saved profile")

    print("== 8. orders API shape on live account (no real orders expected) ==")
    r = curl(["-H", "Cookie: " + cookie, BASE + "/api/account/orders"])
    jo = json.loads(r.stdout)
    print("    ok:", jo.get("ok"), "| orders:", len(jo.get("orders", [])), "(0 = truthful: this QA account has no purchases)")
finally:
    print("== cleanup ==")
    if cookie:
        r = curl(["-X", "POST", "-H", "Cookie: " + cookie, BASE + "/api/auth/logout"])
        try:
            print("    logout:", json.loads(r.stdout).get("ok"))
        except Exception:
            print("    logout: (non-json)")
    if not idt:
        # fallback: sign back in to obtain a token for deletion
        r = curl(["-X", "POST", "-H", "Content-Type: application/json",
                  "-d", json.dumps({"email": QA_EMAIL, "password": QA_PASS, "returnSecureToken": True}),
                  "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=" + KEY])
        try:
            idt = json.loads(r.stdout).get("idToken")
        except Exception:
            idt = None
    if idt:
        r = curl(["-X", "POST", "-H", "Content-Type: application/json",
                  "-d", json.dumps({"idToken": idt, "delete": True}),
                  "https://identitytoolkit.googleapis.com/v1/accounts:update?key=" + KEY])
        dj = json.loads(r.stdout) if r.stdout.strip() else {}
        print("    QA user deleted:", "yes" if dj.get("kind") else ("no: " + r.stdout[:150]))
    else:
        print("    QA user NOT deleted (no token) - report to owner")
    if cookie:
        r = curl(["-H", "Cookie: " + cookie, BASE + "/api/auth/me"])
        print("    session after logout:", r.stdout.strip()[:60])

print("== 9. storefront home still healthy ==")
r = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", BASE + "/"],
                   capture_output=True, text=True)
print("    /:", r.stdout.strip())
print("DONE")
