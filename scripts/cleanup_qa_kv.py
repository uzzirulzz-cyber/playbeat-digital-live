#!/usr/bin/env python3
"""Identify and remove QA-leftover keys in the playbeat KV store.
Reads auth keys, marks those belonging to QA test accounts (uid MyCXr... or
profile docs containing 'Temporary QA profile.'), deletes exactly those,
and prints a summary. Real user keys are never touched."""
import json, subprocess

NS = "bcc870e4a4b24a08b7b110a1c86a7b3e"
ENV = ["CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID"]

def wkv(cmd, key):
    r = subprocess.run(["npx", "wrangler", "kv", "key", cmd, "--namespace-id", NS, "--remote", key],
                       capture_output=True, text=True,
                       env={**{"PATH": "/usr/local/bin:/usr/bin:/bin", "HOME": "/home/z"},
                            "CLOUDFLARE_API_TOKEN": open("/home/z/my-project/scripts/cf_token_334b708f.txt").read().strip(),
                            "CLOUDFLARE_ACCOUNT_ID": "334b708ffc14a0b4d48ebfa47634b423"})
    return r.stdout, r.stderr

QA_UIDS = {"MyCXr71vNEhNpxtWZ2qmVXln3IK2"}  # diag QA user (Firebase account still exists)

profile_keys = ["pb:auth:p:1Gx1MbeLFpMBsJPFL1VaOJpm5N52",
                "pb:auth:p:85wfgYfPSNc6wbLRMlcKDy5tsuk1",
                "pb:auth:p:abeLU1ZgBvNCFE95Uaj7hxrBheU2"]
session_keys = ["pb:auth:s:53506baa759f290ad765c20d4c0b9f16b003ea373047dd2643ef76070c55a069",
                "pb:auth:s:75cec363324e68cb2ac8012dcddb53c6ae52174b5f861aa3e9aca14f717da16f",
                "pb:auth:s:75dee2c5054ede2ee1886a2d27cf1bc56368bd84044e89cc6c52e4746ff57c63",
                "pb:auth:s:93493d04324196079016eef9405796e7854c5c944857158a19484c4228ac153e"]
index_keys = ["pb:auth:u:1Gx1MbeLFpMBsJPFL1VaOJpm5N52",
              "pb:auth:u:73gTZF7MNDecFKf3WLKy9YMKbtM2",
              "pb:auth:u:85wfgYfPSNc6wbLRMlcKDy5tsuk1",
              "pb:auth:u:Fjk4kirj48SUNkUUdxPJAarJHYW2",
              "pb:auth:u:INefUL6DiXc4twfbQCFnpX3ESXR2",
              "pb:auth:u:MyCXr71vNEhNpxtWZ2qmVXln3IK2",
              "pb:auth:u:abeLU1ZgBvNCFE95Uaj7hxrBheU2"]

delete = []
print("--- profile docs ---")
for k in profile_keys:
    out, err = wkv("get", k)
    s = out.strip()
    try:
        d = json.loads(s)
    except Exception:
        d = {"_raw": s[:80]}
    qa = "Temporary QA profile." in s or "QA Page Tester" in s
    uid = k.split(":")[-1]
    print(("QA  " if qa else "real"), k, "->", json.dumps({x: d.get(x) for x in ("displayName", "company", "bio") if x in d})[:160])
    if qa:
        delete.append(k)
        QA_UIDS.add(uid)

print("--- sessions ---")
for k in session_keys:
    out, err = wkv("get", k)
    s = out.strip()
    try:
        d = json.loads(s)
        uid = (d.get("user") or {}).get("uid", "?")
        email = (d.get("user") or {}).get("email", "?")
    except Exception:
        uid, email = "?", "?"
    isqa = uid in QA_UIDS or "qa." in str(email)
    print(("QA  " if isqa else "real"), k[:30] + "...", "->", "uid", uid, "| email", email)
    if isqa:
        delete.append(k)

print("--- session indexes ---")
for k in index_keys:
    uid = k.split(":")[-1]
    out, err = wkv("get", k)
    isqa = uid in QA_UIDS
    print(("QA  " if isqa else "real"), k)
    if isqa:
        delete.append(k)

print("--- deleting", len(delete), "QA keys ---")
for k in delete:
    out, err = wkv("delete", k)
    ok = "Delete the key" in (out + err) or "deleting" in (out + err).lower() or "Success" in (out + err)
    print("   deleted:", k, "| ok:", ok)
print("--- remaining QA leftovers: the Firebase account qa.diag.1795866830@playbeat.digital must be removed from the Firebase console (no admin credentials available here) ---")
