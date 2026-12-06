<template>
  <div>
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1 class="my-1 text-gray-800 font-bold text-xl">WhatsApp Rail</h1>
        <p class="text-gray-400 text-sm">
          Worker: <span class="font-mono">{{ base }}</span> · outbound client deliveries ride this rail
        </p>
      </div>
      <tw-button type="default" :loading="checking" icon="heroicons-outline:refresh" @click="check">
        Refresh status
      </tw-button>
    </div>

    <!-- State alert -->
    <div class="mt-4">
      <tw-alert :type="alertType">
        <span class="font-medium">{{ stateLabel }}</span>
        <span v-if="detail"> — {{ detail }}</span>
        <span v-else> — no worker session token in this browser yet; use the login card below.</span>
      </tw-alert>
    </div>

    <div class="mt-5 grid gap-5 lg:grid-cols-2">
      <!-- Login card -->
      <div class="pb-card p-5">
        <h2 class="text-base font-medium text-gray-800">1 · Exchange password for session token</h2>
        <p class="mt-1 text-xs text-gray-400">
          POST /api/admin/login — returns a 12h session token. The token is kept in this browser's
          sessionStorage and is never displayed, logged or embedded anywhere.
        </p>
        <div class="mt-4 flex flex-col sm:flex-row gap-3">
          <input
            v-model="password"
            type="password"
            class="pb-input sm:flex-1"
            autocomplete="off"
            placeholder="Worker admin password"
            @keydown.enter="login"
          />
          <tw-button type="primary" :loading="loggingIn" icon="heroicons-outline:lock-closed" @click="login">
            Exchange
          </tw-button>
        </div>
        <p v-if="loginMsg" class="mt-3 text-xs rounded-md px-3 py-2" :class="loginOk ? 'bg-green-50 text-green-700 border border-green-200' : 'bg-red-50 text-red-600 border border-red-200'">
          {{ loginMsg }}
        </p>
        <p class="mt-3 text-xs text-gray-400 flex items-center gap-1.5">
          <tw-icon name="heroicons-solid:lock-closed" class="w-4 h-4" />
          Token held client-side: {{ tokenPresent ? 'present in session' : 'absent' }} (value hidden by design).
        </p>
      </div>

      <!-- Send card -->
      <div class="pb-card p-5">
        <h2 class="text-base font-medium text-gray-800">2 · Send a message (CONNECTED only)</h2>
        <p class="mt-1 text-xs text-gray-400">
          POST /api/admin/meta/whatsapp/send — hard-disabled unless the status endpoint reports
          connected: true. No exceptions, no manual override.
        </p>
        <div class="mt-4 space-y-3">
          <input v-model="to" type="text" class="pb-input" placeholder="Recipient (e.g. 8801XXXXXXXXX)" />
          <textarea v-model="text" rows="3" class="pb-input" placeholder="Message text" />
          <div class="flex items-center justify-between">
            <tw-button type="success" :disabled="!connected" :loading="sending" icon="heroicons-outline:paper-airplane" @click="send">
              Send
            </tw-button>
            <span class="text-xs text-gray-400">{{ connected ? 'rail is CONNECTED' : 'send disabled — rail not connected' }}</span>
          </div>
          <p v-if="sendMsg" class="text-xs rounded-md px-3 py-2" :class="sendOk ? 'bg-green-50 text-green-700 border border-green-200' : 'bg-red-50 text-red-600 border border-red-200'">
            {{ sendMsg }}
          </p>
        </div>
      </div>
    </div>

    <!-- CORS honesty -->
    <div class="mt-5">
      <tw-alert type="warn">
        <span class="font-medium">Known SPA limitation (honest by design).</span>
        This panel is a static browser app; the worker does not currently send CORS headers, so
        browsers will usually block these calls and the rail shows UNKNOWN — not a fake green.
        Fix options are in the guide below; the MoonShine PHP panel (server-side proxy) is
        unaffected.
      </tw-alert>
    </div>

    <!-- Fix guide -->
    <div class="mt-5 pb-card p-5">
      <h2 class="text-base font-medium text-gray-800">4-step fix guide</h2>
      <ol class="mt-3 space-y-2 text-sm text-gray-600 list-decimal list-inside">
        <li>On the worker host, restore the WhatsApp session (scan QR / reconnect the Meta WhatsApp API client).</li>
        <li>Confirm the rail server-side: <span class="font-mono text-xs">GET /api/admin/meta/whatsapp</span> with a token from <span class="font-mono text-xs">POST /api/admin/login</span>.</li>
        <li>If this page shows CORS-blocked: add <span class="font-mono text-xs">Access-Control-Allow-Origin</span> (and allow the Authorization header) to the worker responses, or serve this panel same-origin behind a reverse proxy.</li>
        <li>Refresh status here; the send card unlocks only when the rail reports CONNECTED.</li>
      </ol>
    </div>
  </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import TwAlert from '../components/TwAlert.vue'
import TwButton from '../components/TwButton.vue'
import TwIcon from '../components/TwIcon.vue'
import { railLogin, railSend, railStatus, setRailToken, railToken, workerBase } from '../lib/rail.js'
import { store } from '../lib/store.js'

export default {
  name: 'WhatsAppRailPage',
  components: { TwAlert, TwButton, TwIcon },
  setup() {
    const base = workerBase()
    const password = ref('')
    const checking = ref(false)
    const loggingIn = ref(false)
    const sending = ref(false)
    const loginMsg = ref('')
    const loginOk = ref(false)
    const sendMsg = ref('')
    const sendOk = ref(false)
    const to = ref('')
    const text = ref('')

    const connected = computed(() => store.rail.connected === true)
    const stateLabel = computed(() => {
      if (store.rail.checking) return 'CHECKING'
      if (store.rail.connected === true) return 'CONNECTED'
      if (store.rail.connected === false) return 'DOWN'
      return 'UNKNOWN'
    })
    const alertType = computed(() =>
      store.rail.connected === true ? 'success' : store.rail.connected === false ? 'danger' : 'neutral'
    )
    const detail = computed(() => {
      if (store.rail.connected === false && store.rail.error) return store.rail.error
      if (store.rail.connected === true) return 'rail is live — client deliveries can flow'
      if (store.rail.error) return store.rail.error
      return ''
    })
    const tokenPresent = computed(() => !!railToken())

    const check = async () => {
      checking.value = true
      try {
        await railStatus()
      } finally {
        checking.value = false
      }
    }

    const login = async () => {
      loggingIn.value = true
      loginMsg.value = ''
      try {
        const res = await railLogin(password.value)
        loginOk.value = res.ok
        loginMsg.value = res.ok
          ? 'Token obtained and stored in this browser session (value hidden).'
          : res.error || 'Login failed.'
        if (res.ok) await check()
      } finally {
        loggingIn.value = false
        password.value = ''
      }
    }

    const send = async () => {
      sending.value = true
      sendMsg.value = ''
      try {
        const res = await railSend(to.value, text.value)
        sendOk.value = res.ok
        sendMsg.value = res.ok ? 'Sent through the worker rail.' : res.error || 'Send failed.'
      } finally {
        sending.value = false
      }
    }

    onMounted(check)

    return {
      base,
      password,
      checking,
      loggingIn,
      sending,
      loginMsg,
      loginOk,
      sendMsg,
      sendOk,
      to,
      text,
      connected,
      stateLabel,
      alertType,
      detail,
      tokenPresent,
      check,
      login,
      send,
      setRailToken,
    }
  },
}
</script>
