// Tiny shared reactive store: navbar rail pill + last verified-sale state.
import { reactive } from 'vue'
import { railStatus } from './rail.js'

export const store = reactive({
  rail: { connected: null, checking: false, error: null, checkedAt: null },
})

export async function refreshRailStatus() {
  store.rail.checking = true
  try {
    const res = await railStatus()
    store.rail.connected = res.connected
    store.rail.error = res.error
    store.rail.checkedAt = new Date().toISOString()
  } finally {
    store.rail.checking = false
  }
}

export function railStateLabel() {
  if (store.rail.checking) return 'CHECKING'
  if (store.rail.connected === true) return 'CONNECTED'
  if (store.rail.connected === false) return 'DOWN'
  return 'UNKNOWN'
}
