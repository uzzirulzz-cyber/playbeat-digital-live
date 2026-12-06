#!/usr/bin/env python3
"""Add Google service-account (RS256 JWT) support to the playbeat-digital worker.

- googleServiceAccountToken(env, scope): mints an access token from the
  GOOGLE_SERVICE_ACCOUNT_JSON secret (or KV pb:google:sa:v1 fallback) using
  Web Crypto RS256 - no OAuth consent needed.
- adsenseAccessToken: falls back to the service account when no OAuth
  refresh token is connected, so the earnings panel works without consent.
- /api/admin/adsense/status: exposes serviceAccount {configured, email} and
  counts SA as api.connected.
"""
import subprocess

SRC = '/home/z/my-project/pbwork/worker.final.js'

data = open(SRC, 'r', encoding='utf-8').read()

# ---------- 1. replace adsenseAccessToken with SA-aware version ----------
fn_anchor = '''async function adsenseAccessToken(env) {
  const cached = adsenseAccessTokenCache;
  if (cached && cached.exp > Date.now() + 3e4) return cached.token;
  const client = adsenseWebClient(env);
  if (!client) {
    throw adsenseError("Google OAuth client is not configured on this worker (GOOGLE_ADSENSE_CLIENT_ID / GOOGLE_ADSENSE_CLIENT_SECRET secrets).", "NO_OAUTH_CLIENT");
  }
  const refreshToken = await adsenseRefreshToken(env);
  if (!refreshToken) {
    throw adsenseError("AdSense API is not connected yet \\u2014 use Connect Google or paste a refresh token in the AdSense panel.", "NO_REFRESH_TOKEN");
  }
  const res = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      client_id: client.id,
      client_secret: client.secret,
      refresh_token: refreshToken,
      grant_type: "refresh_token"
    }).toString()
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok || !data.access_token) {
    const message = data.error_description || data.error || `Google token refresh failed (HTTP ${res.status}).`;
    throw adsenseError(message, res.status === 400 || res.status === 401 ? "RECONNECT_REQUIRED" : "OAUTH_ERROR");
  }
  adsenseAccessTokenCache = { token: data.access_token, exp: Date.now() + (Number(data.expires_in) || 3600) * 1e3 };
  return data.access_token;
}
__name(adsenseAccessToken, "adsenseAccessToken");'''

fn_new = '''var GOOGLE_SA_KV_KEY = "pb:google:sa:v1";
var googleSaTokenCache = null;
async function googleServiceAccountJson(env) {
  const secret = env?.GOOGLE_SERVICE_ACCOUNT_JSON?.trim();
  if (secret) {
    try {
      return JSON.parse(secret);
    } catch {
    }
  }
  try {
    const raw = await env.PLAYBEAT_KV.get(GOOGLE_SA_KV_KEY);
    if (raw) return JSON.parse(raw);
  } catch {
  }
  return null;
}
__name(googleServiceAccountJson, "googleServiceAccountJson");
function b64urlJson(value) {
  const bytes = new TextEncoder().encode(JSON.stringify(value));
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  return btoa(bin).replace(/\\+/g, "-").replace(/\\//g, "_").replace(/=+$/, "");
}
__name(b64urlJson, "b64urlJson");
function b64urlBin(bin) {
  return btoa(bin).replace(/\\+/g, "-").replace(/\\//g, "_").replace(/=+$/, "");
}
__name(b64urlBin, "b64urlBin");
async function googleServiceAccountToken(env, scope) {
  const cached = googleSaTokenCache;
  if (cached && cached.scope === scope && cached.exp > Date.now() + 3e4) return cached.token;
  const sa = await googleServiceAccountJson(env);
  if (!sa || !sa.client_email || !sa.private_key) return null;
  const now = Math.floor(Date.now() / 1e3);
  const signed = `${b64urlJson({ alg: "RS256", typ: "JWT" })}.${b64urlJson({
    iss: sa.client_email,
    scope,
    aud: sa.token_uri || "https://oauth2.googleapis.com/token",
    iat: now,
    exp: now + 3600
  })}`;
  const pem = String(sa.private_key).trim();
  const der = atob(pem.replace(/-----BEGIN PRIVATE KEY-----/, "").replace(/-----END PRIVATE KEY-----/, "").replace(/\\s+/g, ""));
  const rawKey = new Uint8Array(der.length);
  for (let i = 0; i < der.length; i++) rawKey[i] = der.charCodeAt(i);
  const pk = await crypto.subtle.importKey("pkcs8", rawKey.buffer, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  const sigBuf = await crypto.subtle.sign("RSASSA-PKCS1-v1_5", pk, new TextEncoder().encode(signed));
  let sigBin = "";
  for (const b of new Uint8Array(sigBuf)) sigBin += String.fromCharCode(b);
  const assertion = `${signed}.${b64urlBin(sigBin)}`;
  const res = await fetch(sa.token_uri || "https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({ grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer", assertion }).toString()
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok || !data.access_token) {
    const message = data.error_description || data.error || `Service account token exchange failed (HTTP ${res.status}).`;
    throw adsenseError(message, "SA_ERROR");
  }
  googleSaTokenCache = { scope, token: data.access_token, exp: Date.now() + (Number(data.expires_in) || 3600) * 1e3, email: sa.client_email };
  return data.access_token;
}
__name(googleServiceAccountToken, "googleServiceAccountToken");
async function adsenseAccessToken(env) {
  const cached = adsenseAccessTokenCache;
  if (cached && cached.exp > Date.now() + 3e4) return cached.token;
  const client = adsenseWebClient(env);
  const refreshToken = await adsenseRefreshToken(env);
  let oauthError = null;
  if (client && refreshToken) {
    try {
      const res = await fetch("https://oauth2.googleapis.com/token", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({
          client_id: client.id,
          client_secret: client.secret,
          refresh_token: refreshToken,
          grant_type: "refresh_token"
        }).toString()
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok || !data.access_token) {
        const message = data.error_description || data.error || `Google token refresh failed (HTTP ${res.status}).`;
        throw adsenseError(message, res.status === 400 || res.status === 401 ? "RECONNECT_REQUIRED" : "OAUTH_ERROR");
      }
      adsenseAccessTokenCache = { token: data.access_token, exp: Date.now() + (Number(data.expires_in) || 3600) * 1e3 };
      return data.access_token;
    } catch (err) {
      oauthError = err;
    }
  }
  let saError = null;
  try {
    const saToken = await googleServiceAccountToken(env, ADSENSE_SCOPE);
    if (saToken) {
      adsenseAccessTokenCache = { token: saToken, exp: googleSaTokenCache ? googleSaTokenCache.exp : Date.now() + 36e5 };
      return saToken;
    }
  } catch (err) {
    saError = err;
  }
  if (saError) throw saError;
  if (oauthError) throw oauthError;
  if (!client) {
    throw adsenseError("Google OAuth client is not configured on this worker (GOOGLE_ADSENSE_CLIENT_ID / GOOGLE_ADSENSE_CLIENT_SECRET secrets).", "NO_OAUTH_CLIENT");
  }
  throw adsenseError("AdSense API is not connected yet \\u2014 use Connect Google or paste a refresh token in the AdSense panel.", "NO_REFRESH_TOKEN");
}
__name(adsenseAccessToken, "adsenseAccessToken");'''

c1 = data.count(fn_anchor)
print('adsenseAccessToken anchor:', c1)
if c1 != 1:
    raise SystemExit('anchor mismatch - aborting')
data = data.replace(fn_anchor, fn_new)

# ---------- 2. status handler: surface service account ----------
status_anchor = '''      if (path === "/api/admin/adsense/status" && method === "GET") {
        const cfg = await adsenseConfigFor(env);
        const refreshToken = await adsenseRefreshToken(env);
        const publisherId = adsensePublisherId(env, cfg);
        return json({
          ok: true,
          embed: {
            publisherId,
            publisherConfigured: !!publisherId,
            adsTxt: adsenseAdsTxt(cfg, env).trim(),
            adsTxtUrl: "/ads.txt"
          },
          oauth: {
            clientIdConfigured: !!adsenseWebClient(env),
            manualCodeAvailable: !!adsenseInstalledClient(env),
            manualConsentUrl: adsenseManualConsentUrl(env),
            hasRefreshToken: !!refreshToken,
            redirectUri: ADSENSE_REDIRECT_URI
          },
          api: {
            connected: !!(adsenseWebClient(env) && refreshToken),
            accountId: cfg.apiAccountId || "",
            accountName: cfg.apiAccountName || ""
          },
          fetchedAt: (/* @__PURE__ */ new Date()).toISOString()
        });
      }'''
status_new = '''      if (path === "/api/admin/adsense/status" && method === "GET") {
        const cfg = await adsenseConfigFor(env);
        const refreshToken = await adsenseRefreshToken(env);
        const publisherId = adsensePublisherId(env, cfg);
        const sa = await googleServiceAccountJson(env);
        const saConfigured = !!(sa && sa.client_email);
        return json({
          ok: true,
          embed: {
            publisherId,
            publisherConfigured: !!publisherId,
            adsTxt: adsenseAdsTxt(cfg, env).trim(),
            adsTxtUrl: "/ads.txt"
          },
          oauth: {
            clientIdConfigured: !!adsenseWebClient(env),
            manualCodeAvailable: !!adsenseInstalledClient(env),
            manualConsentUrl: adsenseManualConsentUrl(env),
            hasRefreshToken: !!refreshToken,
            redirectUri: ADSENSE_REDIRECT_URI
          },
          serviceAccount: {
            configured: saConfigured,
            email: saConfigured ? sa.client_email : "",
            projectId: saConfigured ? sa.project_id || "" : ""
          },
          api: {
            connected: !!(adsenseWebClient(env) && refreshToken) || saConfigured,
            accountId: cfg.apiAccountId || "",
            accountName: cfg.apiAccountName || ""
          },
          fetchedAt: (/* @__PURE__ */ new Date()).toISOString()
        });
      }'''
c2 = data.count(status_anchor)
print('status handler anchor:', c2)
if c2 != 1:
    raise SystemExit('status anchor mismatch - aborting')
data = data.replace(status_anchor, status_new)

open(SRC, 'w', encoding='utf-8').write(data)
print('wrote', SRC, len(data), 'bytes')

r = subprocess.run(['node', '--check', SRC], capture_output=True, text=True)
print('node --check:', 'OK' if r.returncode == 0 else r.stderr[:800])
