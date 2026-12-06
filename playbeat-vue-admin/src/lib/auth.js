// Client-side panel gate. This is a UX lock for the static SPA only — it is
// NOT real security. The panel ships no tokens; worker secrets stay on the
// worker. Hash compare against VITE_PB_PASSWORD_SHA256 (SHA-256 of the same
// admin password used by the MoonShine panel).
const KEY = 'pb_panel_session'
const TTL_MS = 12 * 60 * 60 * 1000

export async function sha256Hex(text) {
  const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text))
  return Array.from(new Uint8Array(buf))
    .map((b) => b.toString(16).padStart(2, '0'))
    .join('')
}

export async function panelLogin(password) {
  const expected = String(import.meta.env.VITE_PB_PASSWORD_SHA256 || '').trim().toLowerCase()
  if (!expected) return { ok: false, reason: 'Panel hash not configured (VITE_PB_PASSWORD_SHA256 missing).' }
  const given = (await sha256Hex(String(password || ''))).toLowerCase()
  if (given === expected) {
    const session = { authedAt: Date.now(), expiresAt: Date.now() + TTL_MS }
    sessionStorage.setItem(KEY, JSON.stringify(session))
    return { ok: true }
  }
  return { ok: false, reason: 'Incorrect password.' }
}

export function session() {
  try {
    const s = JSON.parse(sessionStorage.getItem(KEY) || 'null')
    if (s && typeof s.expiresAt === 'number' && s.expiresAt > Date.now()) return s
  } catch {
    /* corrupted session — treat as signed out */
  }
  return null
}

export function panelLogout() {
  sessionStorage.removeItem(KEY)
}

export function isAuthed() {
  return !!session()
}
