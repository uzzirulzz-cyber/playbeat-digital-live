#!/usr/bin/env python3
"""Enable the AdSense Management API on the service-account project (18573703566).

Uses the SA key JSON (upload/gen-lang-client-0751379865-*.json) to mint a
cloud-platform access token, then calls Service Usage enable.
"""
import json, sys, time, glob
import jwt
import requests

SA_FILE = None
for f in glob.glob("/home/z/my-project/upload/gen-lang-client-0751379865-*.json"):
    try:
        d = json.load(open(f))
        if "185737035" in str(d.get("project_id", "")) or "185737035" in str(d.get("client_email", "")):
            SA_FILE = f
            break
    except Exception:
        pass
if not SA_FILE:
    print("No matching SA file found"); sys.exit(1)

sa = json.load(open(SA_FILE))
PROJECT = sa["project_id"]
print("Using SA:", sa["client_email"], "project:", PROJECT)

now = int(time.time())
claims = {
    "iss": sa["client_email"],
    "scope": "https://www.googleapis.com/auth/cloud-platform https://www.googleapis.com/auth/service.management",
    "aud": "https://oauth2.googleapis.com/token",
    "iat": now,
    "exp": now + 3600,
}
tok = jwt.encode(claims, sa["private_key"], algorithm="RS256")
resp = requests.post(
    "https://oauth2.googleapis.com/token",
    data={
        "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
        "assertion": tok,
    },
    timeout=30,
)
access = resp.json().get("access_token")
if not access:
    print("Token exchange failed:", resp.status_code, resp.text[:300]); sys.exit(1)
print("Got access token, len", len(access))

# Check current state
r = requests.get(
    f"https://serviceusage.googleapis.com/v1/projects/{PROJECT}/services/adsense.googleapis.com",
    headers={"Authorization": f"Bearer {access}"},
    timeout=30,
)
print("Current service state:", r.text[:300])

if r.json().get("state") == "ENABLED":
    print("AdSense API already enabled.")
else:
    r2 = requests.post(
        f"https://serviceusage.googleapis.com/v1/projects/{PROJECT}/services/adsense.googleapis.com:enable",
        headers={"Authorization": f"Bearer {access}", "Content-Type": "application/json"},
        timeout=60,
    )
    print("Enable call:", r2.status_code, r2.text[:400])
    if r2.status_code in (200, 429) or "operation" in r2.text:
        print("Enable requested; propagation can take a couple of minutes.")
    else:
        print("Enable FAILED — the SA likely lacks Service Usage Admin on its own project.")
