// Formatting helpers for the PlayBeat panel.

export function money(value) {
  const n = Number(value)
  if (!Number.isFinite(n)) return '—'
  return '$' + n.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

export function money0(value) {
  const n = Number(value)
  if (!Number.isFinite(n)) return '—'
  return '$' + Math.round(n).toLocaleString('en-US')
}

export function dateFmt(iso) {
  if (!iso) return '—'
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return String(iso)
  return d.toLocaleDateString('en-CA') // YYYY-MM-DD
}

export function dateTimeFmt(iso) {
  if (!iso) return '—'
  const d = new Date(iso)
  if (Number.isNaN(d.getTime())) return String(iso)
  return d.toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' })
}

export function txidShort(txid, head = 10, tail = 8) {
  if (!txid) return '—'
  if (txid.length <= head + tail + 1) return txid
  return txid.slice(0, head) + '…' + txid.slice(-tail)
}

export function addrShort(addr) {
  if (!addr) return '—'
  if (addr.length <= 14) return addr
  return addr.slice(0, 8) + '…' + addr.slice(-6)
}

export function daysFromToday(iso) {
  if (!iso) return null
  const d = new Date(iso + 'T00:00:00Z')
  if (Number.isNaN(d.getTime())) return null
  const today = new Date()
  const a = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate())
  const b = Date.UTC(today.getUTCFullYear(), today.getUTCMonth(), today.getUTCDate())
  return Math.round((a - b) / 86400000)
}

export function relDue(iso) {
  const diff = daysFromToday(iso)
  if (diff === null) return ''
  if (diff === 0) return 'due today'
  if (diff === 1) return 'due tomorrow'
  if (diff > 1) return `in ${diff} days`
  if (diff === -1) return '1 day overdue'
  return `${-diff} days overdue`
}
