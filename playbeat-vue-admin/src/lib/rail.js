// Client for the PlayBeat worker admin endpoints (same contract as the
// Argon build's /api/sales/whatsapp route). Called directly from the browser.
// KNOWN LIMITATION (honest by design): the worker does not send CORS headers,
// so most browsers will block these calls from a different origin. The page
// surfaces that failure as UNKNOWN/DOWN instead of hiding it. Remediation is
// documented in DEPLOY.md (add Access-Control-Allow-Origin on the worker, or
// run a same-origin reverse proxy).
const TOKEN_KEY = 'pb_rail_token'

export function workerBase() {
  return String(import.meta.env.VITE_WORKER_BASE || 'https://playbeat.digital').replace(/\/+$/, '')
}

export function railToken() {
  return sessionStorage.getItem(TOKEN_KEY) || ''
}

export function setRailToken(token) {
  if (token) sessionStorage.setItem(TOKEN_KEY, String(token))
  else sessionStorage.removeItem(TOKEN_KEY)
}

function fetchErr(e) {
  const msg = e?.message || String(e)
  if (msg === 'Failed to fetch' || /NetworkError|load failed/i.test(msg)) {
    return 'Browser cannot reach the worker (network or CORS-blocked). The worker does not send CORS headers — see the fix guide below.'
  }
  return msg
}

// Worker rail status. Normalizes the nested connected state (data.data.connected).
export async function railStatus(explicitToken) {
  const token = explicitToken || railToken()
  if (!token) {
    return {
      ok: false,
      connected: null,
      upstreamStatus: null,
      error: 'No worker admin token in this browser session. Exchange the owner password via the login card below.',
      raw: null,
    }
  }
  try {
    const res = await fetch(workerBase() + '/api/admin/meta/whatsapp', {
      headers: { Accept: 'application/json', Authorization: 'Bearer ' + token },
    })
    const data = await res.json().catch(() => null)
    const connected =
      data?.data?.data?.connected ?? data?.data?.connected ?? data?.connected ?? null
    return {
      ok: res.ok,
      connected: typeof connected === 'boolean' ? connected : connected == null ? null : Boolean(connected),
      upstreamStatus: res.status,
      error: res.ok ? null : 'Worker responded HTTP ' + res.status,
      raw: data,
    }
  } catch (e) {
    return { ok: false, connected: null, upstreamStatus: null, error: fetchErr(e), raw: null }
  }
}

// Exchange the owner password for a worker session token (12h). The token is
// kept in sessionStorage and is never rendered anywhere in the UI.
export async function railLogin(password) {
  try {
    const res = await fetch(workerBase() + '/api/admin/login', {
      method: 'POST',
      headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
      body: JSON.stringify({ password: String(password || '') }),
    })
    const data = await res.json().catch(() => null)
    if (!res.ok) {
      return { ok: false, error: 'Worker rejected login (HTTP ' + res.status + ').', raw: data }
    }
    const token = data?.token ?? data?.data?.token ?? data?.data?.sessionToken ?? null
    if (token) setRailToken(String(token))
    return { ok: true, hasToken: !!token, raw: data }
  } catch (e) {
    return { ok: false, error: fetchErr(e), raw: null }
  }
}

// Send a WhatsApp message through the worker rail. Only meaningful when the
// rail is connected — the status endpoint is the truth.
export async function railSend(to, text) {
  const token = railToken()
  if (!token) return { ok: false, error: 'No rail token — log in first.' }
  try {
    const res = await fetch(workerBase() + '/api/admin/meta/whatsapp/send', {
      method: 'POST',
      headers: { Accept: 'application/json', 'Content-Type': 'application/json', Authorization: 'Bearer ' + token },
      body: JSON.stringify({ to: String(to || ''), text: String(text || '') }),
    })
    const data = await res.json().catch(() => null)
    return {
      ok: res.ok,
      error: res.ok ? null : 'Worker responded HTTP ' + res.status,
      raw: data,
    }
  } catch (e) {
    return { ok: false, error: fetchErr(e), raw: null }
  }
}
