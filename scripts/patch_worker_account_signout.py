#!/usr/bin/env python3
"""Patch 4: /account "Sign out" also signs out of Firebase on this device.

Without this, the Firebase JS SDK's persisted browser session silently
re-establishes a server session the next time /login is opened.
The Firebase SDK is lazy-imported on first sign-out click; the web API key
is injected server-side via __API_KEY__ (same practice as /login).
"""
import json
from pathlib import Path

WORKER = Path('/home/z/my-project/pbwork/worker.final.js')
src = WORKER.read_text()


def esc_for_template(js_text):
    return json.dumps(js_text)[1:-1]


def must_replace(text, anchor, new, label):
    count = text.count(anchor)
    assert count == 1, f'{label}: anchor found {count} times (need exactly 1)'
    return text.replace(anchor, new)


# 1. accountPageResponse injects the API key into the template
RESP_OLD = '  const html = ACCOUNT_PAGE_TEMPLATE.replace("__ACCOUNT_USER__", () => JSON.stringify(withSince));'
RESP_NEW = '''  const apiKey = await firebaseApiKey(env);
  const html = ACCOUNT_PAGE_TEMPLATE
    .replace("__ACCOUNT_USER__", () => JSON.stringify(withSince))
    .replace("__API_KEY__", () => apiKey);'''
src = must_replace(src, RESP_OLD, RESP_NEW, 'accountPageResponse key injection')

# 2. sign-out handler in the embedded account page template
OLD_JS = '''$("btn-signout").addEventListener("click", async () => {
  await fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
  location.href = "/";
});'''
NEW_JS = '''$("btn-signout").addEventListener("click", async () => {
  await fetch("/api/auth/logout", { method: "POST" }).catch(() => {});
  try {
    const [{ initializeApp }, { getAuth, signOut }] = await Promise.all([
      import("https://www.gstatic.com/firebasejs/11.6.0/firebase-app.js"),
      import("https://www.gstatic.com/firebasejs/11.6.0/firebase-auth.js")
    ]);
    const app = initializeApp({
      apiKey: "__API_KEY__",
      authDomain: "spry-function-g6shk.firebaseapp.com",
      projectId: "spry-function-g6shk"
    });
    await signOut(getAuth(app));
  } catch (e) {
  }
  location.href = "/";
});'''
src = must_replace(src, esc_for_template(OLD_JS), esc_for_template(NEW_JS), 'account sign-out firebase')

WORKER.write_text(src)

# keep the source template in sync for future re-patches
PAGE = Path('/home/z/my-project/scripts/account_page.html')
page = PAGE.read_text()
page = page.replace(OLD_JS, NEW_JS)
PAGE.write_text(page)
print('patch4 OK; new size:', len(src))
