<template>
  <div class="min-h-screen bg-gray-50 flex items-center justify-center px-4">
    <div class="w-full max-w-sm">
      <div class="pb-card p-8">
        <div class="flex flex-col items-center">
          <div class="w-14 h-14 rounded-xl bg-purple-400 flex items-center justify-center">
            <span class="text-white font-bold text-2xl leading-none">PB</span>
          </div>
          <h1 class="mt-4 text-lg font-bold text-gray-800">PlayBeat Digital</h1>
          <p class="text-gray-400 text-sm">Sales Operations Panel</p>
        </div>

        <form class="mt-8 space-y-4" @submit.prevent="submit">
          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1.5" for="panel-password">Panel password</label>
            <input
              id="panel-password"
              v-model="password"
              type="password"
              class="pb-input"
              autocomplete="current-password"
              placeholder="••••••••"
            />
          </div>
          <p v-if="error" class="text-xs text-red-600 bg-red-50 border border-red-200 rounded-md px-3 py-2">
            {{ error }}
          </p>
          <tw-button type="primary" size="lg" class="w-full" :loading="checking" @click="submit">
            Sign in
          </tw-button>
        </form>
      </div>

      <div class="mt-4 rounded-lg border border-gray-200 bg-white p-4 text-xs text-gray-400 leading-5">
        <p class="flex items-start gap-2">
          <tw-icon name="heroicons-solid:information-circle" class="w-4 h-4 mt-0.5 shrink-0" />
          Client-side gate for the UI only. This bundle ships no secrets: same admin password as the
          MoonShine panel; worker session tokens are exchanged at runtime and kept per-browser
          session, never displayed or embedded.
        </p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import TwButton from '../components/TwButton.vue'
import TwIcon from '../components/TwIcon.vue'
import { panelLogin } from '../lib/auth.js'

export default {
  name: 'LoginPage',
  components: { TwButton, TwIcon },
  setup() {
    const router = useRouter()
    const password = ref('')
    const error = ref('')
    const checking = ref(false)

    const submit = async () => {
      if (checking.value) return
      checking.value = true
      error.value = ''
      try {
        const res = await panelLogin(password.value)
        if (res.ok) {
          router.push({ name: 'overview' })
        } else {
          error.value = res.reason || 'Incorrect password.'
        }
      } catch (e) {
        error.value = 'Login failed: ' + (e?.message || e)
      } finally {
        checking.value = false
        password.value = ''
      }
    }

    return { password, error, checking, submit }
  },
}
</script>
