#!/usr/bin/env python3
"""Configure gen-lang-client-0365890093 as the Firebase Auth backend for
playbeat.digital: inspect config, enable apikeys, list keys and web apps."""
import json
import time
import urllib.error
import urllib.request

SA_PATH = "/home/z/my-project/upload/gen-lang-client-0365890093-65dcca902fb6.json"
PROJECT = "gen-lang-client-0365890093"
PNUM = "695434890624"
SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/firebase",
    "https://www.googleapis.com/auth/identitytoolkit",
]


def b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode() if False else __import__("base64").urlsafe_b64encode(b).rstrip(b"=").decode()


def mint_token() -> str:
    import base64
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    sa = json.load(open(SA_PATH))
    now = int(time.time())
    header = base64.urlsafe_b64encode(json.dumps({"alg": "RS256", "typ": "JWT"}).encode()).rstrip(b"=").decode()
    claims = base64.urlsafe_b64encode(json.dumps({
        "iss": sa["client_email"], "scope": " ".join(SCOPES),
        "aud": sa["token_uri"], "iat": now, "exp": now + 3300,
    }).encode()).rstrip(b"=").decode()
    key = load_pem_private_key(sa["private_key"].encode(), password=None)
    sig = key.sign(f"{header}.{claims}".encode(), padding.PKCS1v15(), hashes.SHA256())
    jwt = f"{header}.{claims}.{base64.urlsafe_b64encode(sig).rstrip(b'=').decode()}"
    data = urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": jwt}).encode()
    with urllib.request.urlopen(urllib.request.Request(sa["token_uri"], data=data), timeout=30) as r:
        return json.loads(r.read().decode())["access_token"]


def call(url: str, token: str, method="GET", body=None):
    req = urllib.request.Request(url, method=method, headers={"Authorization": f"Bearer {token}"})
    if body is not None:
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


def main():
    tok = mint_token()
    print("[auth] token minted")

    st, d = call(f"https://serviceusage.googleapis.com/v1/projects/{PROJECT}/services/apikeys.googleapis.com:enable", tok, "POST")
    print("[enable apikeys api]", st, json.dumps(d)[:150])
    time.sleep(3)

    st, d = call(f"https://identitytoolkit.googleapis.com/v2/projects/{PNUM}/config", tok)
    print("[idtoolkit config]", st)
    print(json.dumps(d, indent=1)[:2400])

    st, d = call(f"https://apikeys.googleapis.com/v1/projects/{PROJECT}/apiKeys", tok)
    print("[apikeys]", st)
    for k in d.get("keys", []):
        print("   ", k.get("keyString"), "| targets:", k.get("restrictions", {}).get("apiTargets", []))

    st, d = call(f"https://firebase.googleapis.com/v1beta1/projects/{PROJECT}/webApps", tok)
    print("[webApps]", st, json.dumps(d)[:600])

    st, d = call(f"https://firestore.googleapis.com/v1/projects/{PROJECT}/databases", tok)
    print("[firestore dbs]", st, [x.get("name") for x in d.get("databases", [])])

    # Firestore rules for the AI Studio DB
    DB = "ai-studio-408188ba-c856-4b4b-8a87-d5aaba5e08e3"
    st, d = call(f"https://firestore.googleapis.com/v1/projects/{PROJECT}/databases/{DB}", tok)
    print("[db]", st, json.dumps({k: d.get(k) for k in ("name", "type", "locationId", "databaseEditionType")})[:300])


if __name__ == "__main__":
    main()
