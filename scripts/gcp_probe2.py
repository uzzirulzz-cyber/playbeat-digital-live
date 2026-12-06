#!/usr/bin/env python3
"""Probe a Google service account: mint token, test permissions on its own project."""
import base64
import json
import sys
import time
import urllib.parse
import urllib.request

SA_PATH = sys.argv[1]
PROJECT_ID = json.load(open(SA_PATH))["project_id"]
SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/firebase",
    "https://www.googleapis.com/auth/identitytoolkit",
]


def b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def mint_token() -> str:
    sa = json.load(open(SA_PATH))
    now = int(time.time())
    header = b64url(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    claims = b64url(json.dumps({
        "iss": sa["client_email"], "scope": " ".join(SCOPES),
        "aud": sa["token_uri"], "iat": now, "exp": now + 3300,
    }).encode())
    from cryptography.hazmat.primitives.serialization import load_pem_private_key
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import padding
    key = load_pem_private_key(sa["private_key"].encode(), password=None)
    sig = key.sign(f"{header}.{claims}".encode(), padding.PKCS1v15(), hashes.SHA256())
    jwt = f"{header}.{claims}.{b64url(sig)}"
    data = urllib.parse.urlencode({
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer", "assertion": jwt,
    }).encode()
    with urllib.request.urlopen(urllib.request.Request(sa["token_uri"], data=data), timeout=30) as r:
        return json.loads(r.read().decode())["access_token"]


def call(url: str, token: str):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode())
        except Exception:
            return e.code, {}


def main():
    tok = mint_token()
    print(f"[{PROJECT_ID}] token minted OK")
    checks = [
        ("project", f"https://cloudresourcemanager.googleapis.com/v1/projects/{PROJECT_ID}"),
        ("billing", f"https://cloudbilling.googleapis.com/v1/projects/{PROJECT_ID}/billingInfo"),
        ("enabled-apis", f"https://serviceusage.googleapis.com/v1/projects/{PROJECT_ID}/services?filter=state:ENABLED&pageSize=200"),
        ("firebase", f"https://firebase.googleapis.com/v1beta1/projects/{PROJECT_ID}"),
        ("idtoolkit-config", f"https://identitytoolkit.googleapis.com/v2/projects/{PROJECT_ID}/config"),
        ("apikeys", f"https://apikeys.googleapis.com/v1/projects/{PROJECT_ID}/apiKeys"),
        ("firestore-dbs", f"https://firestore.googleapis.com/v1/projects/{PROJECT_ID}/databases"),
    ]
    for label, url in checks:
        st, d = call(url, tok)
        out = ""
        if label == "enabled-apis" and st == 200:
            svcs = [s["name"].split("/services/")[-1] for s in d.get("services", [])]
            out = str([s for s in svcs if any(k in s for k in ("identitytoolkit", "firebase", "firestore", "apikeys", "storage"))])
        elif label == "apikeys" and st == 200:
            out = str([(k.get("keyString", "")[:10] + "..." + k.get("keyString", "")[-4:], k.get("restrictions", {}).get("apiTargets", [])) for k in d.get("keys", [])])
        else:
            out = json.dumps(d)[:260]
        print(f"[{label}] {st} {out}")


if __name__ == "__main__":
    main()
