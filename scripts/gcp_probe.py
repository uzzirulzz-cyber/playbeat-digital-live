#!/usr/bin/env python3
"""Mint an access token from the uploaded Google service account and probe
project gen-lang-client-0751379865: IAM, billing, enabled APIs, API keys,
Firebase registration. Prints a compact report; never prints the private key."""
import base64
import json
import time
import urllib.parse
import urllib.request

SA_PATH = "/home/z/my-project/upload/gen-lang-client-0751379865-85320fab6477.json"
TOKEN_CACHE = "/home/z/my-project/scripts/.gcp_token_cache.json"
SCOPES = [
    "https://www.googleapis.com/auth/cloud-platform",
    "https://www.googleapis.com/auth/firebase",
    "https://www.googleapis.com/auth/identitytoolkit",
    "https://www.googleapis.com/auth/cloud-billing",
]
PROJECT = "gen-lang-client-0751379865"


def b64url(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def mint_token() -> str:
    try:
        cache = json.load(open(TOKEN_CACHE))
        if cache.get("expiresAt", 0) > time.time() + 120:
            return cache["token"]
    except Exception:
        pass
    sa = json.load(open(SA_PATH))
    now = int(time.time())
    header = b64url(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
    claims = b64url(json.dumps({
        "iss": sa["client_email"],
        "scope": " ".join(SCOPES),
        "aud": sa["token_uri"],
        "iat": now,
        "exp": now + 3300,
    }).encode())
    signing_input = f"{header}.{claims}".encode()
    try:
        from cryptography.hazmat.primitives.serialization import load_pem_private_key
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import padding
        key = load_pem_private_key(sa["private_key"].encode(), password=None)
        sig = key.sign(signing_input, padding.PKCS1v15(), hashes.SHA256())
    except ImportError:
        import tempfile, os, subprocess
        with tempfile.NamedTemporaryFile("w", suffix=".pem", delete=False) as f:
            f.write(sa["private_key"])
            keypath = f.name
        try:
            r = subprocess.run(["openssl", "dgst", "-sha256", "-sign", keypath, "-binary"],
                               input=signing_input, capture_output=True)
            if r.returncode != 0:
                raise SystemExit("openssl signing failed: " + r.stderr.decode()[:300])
            sig = r.stdout
        finally:
            os.unlink(keypath)
    jwt = f"{header}.{claims}.{b64url(sig)}"
    data = urllib.parse.urlencode({
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
        "assertion": jwt,
    }).encode()
    with urllib.request.urlopen(urllib.request.Request(sa["token_uri"], data=data), timeout=30) as resp:
        tok = json.loads(resp.read().decode())
    json.dump({"token": tok["access_token"], "expiresAt": now + int(tok.get("expires_in", 3600)) - 300},
              open(TOKEN_CACHE, "w"))
    return tok["access_token"]


def call(url: str, token: str, method="GET", body=None):
    req = urllib.request.Request(url, method=method, headers={"Authorization": f"Bearer {token}"})
    if body is not None:
        req.add_header("Content-Type", "application/json")
        req.data = json.dumps(body).encode()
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
    print("[auth] access token minted OK (masked):", tok[:12] + "...")

    st, d = call(f"https://cloudresourcemanager.googleapis.com/v1/projects/{PROJECT}", tok)
    print("[project]", st, d.get("projectNumber"), d.get("lifecycleState"), d.get("name"))

    st, d = call(f"https://cloudbilling.googleapis.com/v1/projects/{PROJECT}/billingInfo", tok)
    print("[billing]", st, "billingEnabled=", d.get("billingEnabled"))

    st, d = call(f"https://serviceusage.googleapis.com/v1/projects/{PROJECT}/services?filter=state:ENABLED&pageSize=200", tok)
    svcs = [s["name"].split("/services/")[-1] for s in d.get("services", [])]
    interesting = [s for s in svcs if any(k in s for k in ("identitytoolkit", "firebase", "firestore", "apikeys", "iam", "cloudresourcemanager", "serviceusage"))]
    print("[enabled apis]", st, interesting)

    st, d = call(f"https://apikeys.googleapis.com/v1/projects/{PROJECT}/apiKeys", tok)
    keys = [(k.get("name", "").split("/")[-1], k.get("keyString", "")[:12] + "..." + k.get("keyString", "")[-4:],
             k.get("restrictions", {}).get("apiTargets", [])) for k in d.get("keys", [])]
    print("[api keys]", st)
    for k in keys:
        print("   ", k)

    st, d = call(f"https://firebase.googleapis.com/v1beta1/projects/{PROJECT}", tok)
    print("[firebase registered]", st, json.dumps(d)[:200])

    st, d = call(f"https://identitytoolkit.googleapis.com/v2/projects/{PROJECT}/config", tok)
    print("[identitytoolkit config]", st, json.dumps(d)[:400])


if __name__ == "__main__":
    main()
