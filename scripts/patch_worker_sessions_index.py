#!/usr/bin/env python3
"""Follow-up patch: robust session listing/revocation.

Problem: KV `list` lags behind fresh writes (new sessions invisible for up to
a minute), so the sessions card could miss the current device and
revoke-others could miss brand-new sessions.

Fix:
- createAuthSession now also maintains a per-uid session index (pb:auth:u:<uid>)
  - KV get() shows fresh writes much more reliably than list()
- accountSessionsFor: index first, list scan second (legacy sessions),
  current device always included as a synthetic row
- revoke-others: victims = index union list scan, then prune the index
"""
import json
from pathlib import Path

WORKER = Path('/home/z/my-project/pbwork/worker.final.js')
src = WORKER.read_text()


def must_replace(text, anchor, new, label):
    count = text.count(anchor)
    assert count == 1, f'{label}: anchor found {count} times (need exactly 1)'
    return text.replace(anchor, new)


# 1. index prefix constant
src = must_replace(
    src,
    'var PROFILE_KV_PREFIX = "pb:auth:p:";',
    'var PROFILE_KV_PREFIX = "pb:auth:p:";\nvar SESSION_INDEX_PREFIX = "pb:auth:u:";',
    'index prefix',
)

# 2. createAuthSession maintains the per-uid index
CREATE_OLD = '''  await env.PLAYBEAT_KV.put(AUTH_KV_PREFIX + token, JSON.stringify(record), {
    expirationTtl: AUTH_SESSION_TTL
  });
  return { token, record };
}'''
CREATE_NEW = '''  await env.PLAYBEAT_KV.put(AUTH_KV_PREFIX + token, JSON.stringify(record), {
    expirationTtl: AUTH_SESSION_TTL
  });
  try {
    const idxRaw = await env.PLAYBEAT_KV.get(SESSION_INDEX_PREFIX + record.user.uid);
    const idx = idxRaw ? JSON.parse(idxRaw) : [];
    if (Array.isArray(idx)) {
      const next = idx.filter((e) => e && e.t !== token).concat([{ t: token, c: record.createdAt }]).slice(-50);
      await env.PLAYBEAT_KV.put(SESSION_INDEX_PREFIX + record.user.uid, JSON.stringify(next));
    }
  } catch {
  }
  return { token, record };
}'''
src = must_replace(src, CREATE_OLD, CREATE_NEW, 'createAuthSession index')

# 3. replace accountSessionsFor entirely
SESS_START = 'async function accountSessionsFor(env, user, currentToken) {'
i = src.index(SESS_START)
j = src.index('__name(accountSessionsFor, "accountSessionsFor");') + len('__name(accountSessionsFor, "accountSessionsFor");')
SESS_NEW = '''async function accountSessionsFor(env, user, currentToken, currentCreatedAt) {
  const out = [];
  const seen = new Set();
  const push = (token, createdAt, isCurrent, label) => {
    const suffix = String(token || "").slice(-6);
    if (!suffix || seen.has(suffix)) return;
    seen.add(suffix);
    out.push({ tokenSuffix: suffix, createdAt: createdAt || "", current: !!isCurrent, userLabel: label || "" });
  };
  try {
    const idxRaw = await env.PLAYBEAT_KV.get(SESSION_INDEX_PREFIX + user.uid);
    const idx = idxRaw ? JSON.parse(idxRaw) : [];
    for (const e of Array.isArray(idx) ? idx : []) {
      try {
        const raw = await env.PLAYBEAT_KV.get(AUTH_KV_PREFIX + e.t);
        if (!raw) continue;
        const rec = JSON.parse(raw);
        const u = rec.user || {};
        if (user.uid && u.uid && u.uid !== user.uid) continue;
        push(e.t, rec.createdAt || e.c, currentToken && e.t === currentToken, u.email || u.phoneNumber || u.displayName || "");
      } catch {
      }
    }
  } catch {
  }
  try {
    let done = false;
    let cursor;
    while (!done && out.length < 50) {
      const it = await env.PLAYBEAT_KV.list({ prefix: AUTH_KV_PREFIX, cursor });
      for (const k of it.keys) {
        const token = k.name.slice(AUTH_KV_PREFIX.length);
        if (seen.has(token.slice(-6))) continue;
        try {
          const raw = await env.PLAYBEAT_KV.get(k.name);
          if (!raw) continue;
          const rec = JSON.parse(raw);
          const u = rec.user || {};
          if (user.uid && u.uid !== user.uid) continue;
          push(token, rec.createdAt || "", currentToken && token === currentToken, u.email || u.phoneNumber || u.displayName || "");
        } catch {
        }
      }
      done = it.list_complete;
      cursor = it.cursor;
    }
  } catch {
  }
  if (currentToken && !seen.has(currentToken.slice(-6))) {
    push(currentToken, currentCreatedAt || "", true, user.email || user.phoneNumber || user.displayName || "");
  }
  return out.slice().sort((a, b) => (b.current ? 1 : 0) - (a.current ? 1 : 0));
}
__name(accountSessionsFor, "accountSessionsFor");'''
src = src[:i] + SESS_NEW + src[j:]

# 4. sessions route passes current session createdAt
ROUTE_SESS_OLD = '''        const list = await accountSessionsFor(env, session.user, cookies[AUTH_COOKIE_NAME]);'''
ROUTE_SESS_NEW = '''        const list = await accountSessionsFor(env, session.user, cookies[AUTH_COOKIE_NAME], session.createdAt);'''
src = must_replace(src, ROUTE_SESS_OLD, ROUTE_SESS_NEW, 'sessions route call')

# 5. replace revoke-others route body
REVOKE_START = '      if (path === "/api/account/sessions/revoke-others" && method === "POST") {'
i = src.index(REVOKE_START)
j = src.index('      if (path === "/api/account/orders" && method === "GET") {')
REVOKE_NEW = '''      if (path === "/api/account/sessions/revoke-others" && method === "POST") {
        const session = await getAuthSession(env, request);
        if (!session) return json({ ok: false, error: "Not signed in.", code: "NO_SESSION" }, 401);
        const cookies = parseCookies(request);
        const currentKey = AUTH_KV_PREFIX + (cookies[AUTH_COOKIE_NAME] || "");
        const victims = new Set();
        try {
          const idxRaw = await env.PLAYBEAT_KV.get(SESSION_INDEX_PREFIX + session.user.uid);
          const idx = idxRaw ? JSON.parse(idxRaw) : [];
          for (const e of Array.isArray(idx) ? idx : []) {
            if (e && e.t && AUTH_KV_PREFIX + e.t !== currentKey) victims.add(AUTH_KV_PREFIX + e.t);
          }
        } catch {
        }
        try {
          let done = false;
          let cursor;
          while (!done) {
            const it = await env.PLAYBEAT_KV.list({ prefix: AUTH_KV_PREFIX, cursor });
            for (const k of it.keys) {
              if (k.name === currentKey) continue;
              try {
                const raw = await env.PLAYBEAT_KV.get(k.name);
                if (!raw) continue;
                const rec = JSON.parse(raw);
                if (session.user.uid && rec.user && rec.user.uid === session.user.uid) victims.add(k.name);
              } catch {
              }
            }
            done = it.list_complete;
            cursor = it.cursor;
          }
        } catch {
        }
        let revoked = 0;
        for (const name of victims) {
          try {
            await env.PLAYBEAT_KV.delete(name);
            revoked++;
          } catch {
          }
        }
        try {
          const idxRaw = await env.PLAYBEAT_KV.get(SESSION_INDEX_PREFIX + session.user.uid);
          const idx = idxRaw ? JSON.parse(idxRaw) : [];
          const next = (Array.isArray(idx) ? idx : []).filter((e) => e && AUTH_KV_PREFIX + e.t === currentKey);
          await env.PLAYBEAT_KV.put(SESSION_INDEX_PREFIX + session.user.uid, JSON.stringify(next));
        } catch {
        }
        return authJson({ ok: true, revoked });
      }
'''
src = src[:i] + REVOKE_NEW + src[j:]

WORKER.write_text(src)
print('patch2 OK; new size:', len(src))
