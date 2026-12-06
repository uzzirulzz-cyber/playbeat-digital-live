#!/usr/bin/env python3
"""Fix Playbeat Digital sign-up auth by making gen-lang-client-0365890093
("Gemini Project 01") the Firebase Auth backend, using the uploaded service
account. Idempotent. Steps:
  1. ensure apikeys API, get/create a web API key
  2. PATCH identitytoolkit config: authorizedDomains += playbeat.digital,
     email sign-in enabled, phone sign-in enabled (+ one test number)
  3. enable google.com default supported IdP
  4. end-to-end test: signUp -> Firestore user doc -> delete
  5. phone test via whitelisted test number
Prints a final report. Never prints the private key."""
import base64
import json
import time
import urllib.error
import urllib.parse
import urllib.request

SA_PATH = "/home/z/my-project/upload/gen-lang-client-0365890093-65dcca902fb6.json"
PROJECT = "gen-lang-client-0365890093"
PNUM = "695434890624"
APP_ID = "1:695434890624:web:08f0fa101f18b58f3c0565"
AUTH_DOMAIN = f"{PROJECT}.firebaseapp.com"
FIRESTORE_DB = "ai-studio-408188ba-c856-4b4b-8a87-d5aaba5e08e3"
DOMAINS = ["playbeat.digital", "www.playbeat.digital"]
TEST_PHONE = "+923001234567"
TEST_PHONE_CODE = "610120"
TEST_EMAIL = "playbeat-auth-test@playbeat-test.local"
TEST_PASSWORD = "PbAuthTest-" + str(int(time.time()))
SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/firebase",
    "https://www.googleapis.com/auth/identitytoolkit",
]
STATE_FILE = "/home/z/my-project/scripts/firebase_fix_state.json"


def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def mint_token() -> str:
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    sa = json.load(open(SA_PATH))
    now = int(time.time())
    h = b64u(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    c = b64u(json.dumps({"iss": sa["client_email"], "scope": " ".join(SCOPES),
                         "aud": sa["token_uri"], "iat": now, "exp": now + 3300}).encode())
    key = load_pem_private_key(sa["private_key"].encode(), password=None)
    sig = key.sign(f"{h}.{c}".encode(), padding.PKCS1v15(), hashes.SHA256())
    jwt = f"{h}.{c}.{b64u(sig)}"
    data = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                   "assertion": jwt}).encode()
    with urllib.request.urlopen(urllib.request.Request(sa["token_uri"], data=data), timeout=30) as r:
        return json.loads(r.read().decode())["access_token"]


def call(url, tok, method="GET", body=None, form=False):
    req = urllib.request.Request(url, method=method, headers={"Authorization": f"Bearer {tok}"})
    if body is not None:
        if form:
            req.data = urllib.parse.urlencode(body).encode()
            req.add_header("Content-Type", "application/x-www-form-urlencoded")
        else:
            req.add_header("Content-Type", "application/json")
            req.data = json.dumps(body).encode()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {}
    except Exception as e:
        return 0, {"error": str(e)}


def err_msg(d):
    return d.get("error", {}).get("message", json.dumps(d)[:200]) if isinstance(d, dict) else str(d)


def main():
    tok = mint_token()
    print("[0] token minted")
    state = {}
    try:
        state = json.load(open(STATE_FILE))
    except Exception:
        pass

    # ---- 1. API key ----
    key = state.get("apiKey")
    if not key:
        st, d = call(f"https://apikeys.googleapis.com/v1/projects/{PROJECT}/apiKeys", tok)
        print(f"[1] apikeys list: {st}", (json.dumps(d)[:200] if st != 200 else ""))
        if st == 200 and d.get("keys"):
            key = d["keys"][0].get("keyString")
            print(f"[1] existing key found: {key[:10]}...{key[-4:]}")
        if not key:
            time.sleep(10)
            st, d = call(f"https://apikeys.googleapis.com/v1/projects/{PROJECT}/apiKeys",
                         tok, "POST", {"displayName": "playbeat-auth-web"})
            print(f"[1] create key: {st} {'' if st == 200 else err_msg(d)[:200]}")
            key = d.get("keyString")
        if not key:
            raise SystemExit("could not obtain an API key — aborting")
        state["apiKey"] = key
        json.dump(state, open(STATE_FILE, "w"))
    print(f"[1] using API key {key[:10]}...{key[-4:]}")

    # ---- 2. identitytoolkit config ----
    st, cfg = call(f"https://identitytoolkit.googleapis.com/v2/projects/{PNUM}/config", tok)
    print(f"[2] current config: {st}")
    domains = cfg.get("authorizedDomains", [])
    need_domains = [x for x in DOMAINS if x not in domains]
    sign_in = cfg.get("signIn", {})
    email_on = (sign_in.get("email") or {}).get("enabled")
    phone_on = (sign_in.get("phoneNumber") or {}).get("enabled")
    patch = {}
    masks = []
    if need_domains:
        patch["authorizedDomains"] = domains + need_domains
        masks.append("authorizedDomains")
    body_email = {"enabled": True}
    if not email_on:
        patch["email"] = body_email  # nested path via signIn prefix in mask
        masks.append("signIn.email")
    if not phone_on:
        patch["phoneNumber"] = {"enabled": True, "testPhoneNumbers": {TEST_PHONE: TEST_PHONE_CODE}}
        masks.append("signIn.phoneNumber")
    if masks:
        # PATCH on the signIn fields must be nested under signIn
        body = {}
        if "authorizedDomains" in masks:
            body["authorizedDomains"] = patch["authorizedDomains"]
        for f in ("email", "phoneNumber"):
            if f"signIn.{f}" in masks:
                body[f] = patch[f]
        st, d = call(f"https://identitytoolkit.googleapis.com/v2/projects/{PNUM}/config?"
                     f"updateMask={','.join(masks)}", tok, "PATCH", body)
        print(f"[2] PATCH config (masks={masks}): {st} {'OK' if st == 200 else err_msg(d)[:300]}")

    # ---- 3. google.com IdP ----
    st, d = call(f"https://identitytoolkit.googleapis.com/v2/projects/{PNUM}/defaultSupportedIdpConfigs/google.com",
                 tok, "PATCH", {"enabled": True}, ) if False else (None, None)
    # try both documented paths
    for url, tag in [
        (f"https://identitytoolkit.googleapis.com/v2/projects/{PNUM}/defaultSupportedIdpConfigs/google.com?updateMask=enabled", "v2/projects"),
        (f"https://identitytoolkit.googleapis.com/v2/defaultSupportedIdpConfigs/google.com?updateMask=enabled&project={PROJECT}", "v2/root"),
    ]:
        st, d = call(url, tok, "PATCH", {"enabled": True})
        print(f"[3] google IdP enable ({tag}): {st} {'OK' if st == 200 else err_msg(d)[:200]}")
        if st == 200:
            break

    # ---- verify final config ----
    st, cfg = call(f"https://identitytoolkit.googleapis.com/v2/projects/{PNUM}/config", tok)
    si = cfg.get("signIn", {})
    print(f"[4] final config: email.enabled={si.get('email', {}).get('enabled')} "
          f"phone.enabled={si.get('phoneNumber', {}).get('enabled')} "
          f"domains={cfg.get('authorizedDomains', [])}")

    # ---- 5. end-to-end email signUp test ----
    st, d = call(f"https://identitytoolkit.googleapis.com/v1/accounts:signUp?key={key}", tok,
                 "POST", {"email": TEST_EMAIL, "password": TEST_PASSWORD})
    if st == 200:
        uid = d.get("localId")
        idt = d.get("idToken")
        print(f"[5] signUp OK: uid={uid[:12]}... (will delete after Firestore test)")
        # Firestore write as the new user
        doc_url = (f"https://firestore.googleapis.com/v1/projects/{PROJECT}/databases/{FIRESTORE_DB}"
                   f"/documents/users/{uid}")
        body = {"fields": {"uid": {"stringValue": uid}, "role": {"stringValue": "customer"},
                           "provider": {"stringValue": "password"},
                           "createdAt": {"stringValue": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}}}
        fst, fd = call(doc_url, idt, "PATCH" if False else "POST", body)
        print(f"[5] Firestore users doc write (as user): {fst} {'OK' if fst in (200, 201) else err_msg(fd)[:300]}")
        if fst in (200, 201):
            rst, rd = call(doc_url, idt)
            print(f"[5] Firestore read-back: {rst} role={rd.get('fields', {}).get('role', {}).get('stringValue')}")
        dst, dd = call(doc_url, idt, "DELETE")
        print(f"[5] Firestore doc cleanup: {dst}")
        dlt, _ = call(f"https://identitytoolkit.googleapis.com/v1/accounts:delete?key={key}", tok,
                      "POST", {"idToken": idt})
        print(f"[5] test user delete: {dlt}")
    else:
        print(f"[5] signUp FAILED: {err_msg(d)[:300]}")

    # ---- 6. phone test via test number ----
    st, d = call(f"https://identitytoolkit.googleapis.com/v1/accounts:sendVerificationCode?key={key}",
                 tok, "POST", {"phoneNumber": TEST_PHONE, "recaptchaToken": "test"})
    if st == 200 and d.get("sessionInfo"):
        sess = d["sessionInfo"]
        print(f"[6] phone sendVerificationCode (test number): OK sessionInfo={sess[:14]}...")
        st2, d2 = call(f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPhoneNumber?key={key}",
                       tok, "POST", {"sessionInfo": sess, "code": TEST_PHONE_CODE})
        print(f"[6] signInWithPhoneNumber: {st2} {'OK uid=' + d2.get('localId', '')[:10] if st2 == 200 else err_msg(d2)[:200]}")
        if st2 == 200:
            call(f"https://identitytoolkit.googleapis.com/v1/accounts:delete?key={key}", tok,
                 "POST", {"idToken": d2.get("idToken")})
            print("[6] phone test user deleted")
    else:
        print(f"[6] phone sendVerificationCode: {st} {err_msg(d)[:300]}")

    state["authDomain"] = AUTH_DOMAIN
    state["appId"] = APP_ID
    state["projectId"] = PROJECT
    state["senderId"] = PNUM
    state["firestoreDb"] = FIRESTORE_DB
    json.dump(state, open(STATE_FILE, "w"))
    print("[done] state saved to scripts/firebase_fix_state.json")


if __name__ == "__main__":
    main()
