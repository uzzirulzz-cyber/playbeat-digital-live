<template>
  <div
    class="fixed z-20 top-0 left-0 lg:left-64 right-0 h-14 bg-white border-b border-gray-200 flex flex-row items-center justify-between px-5"
  >
    <h3 class="text-sm font-medium text-gray-600">Welcome, Owner</h3>
    <div class="flex items-center">
      <!-- Rail status pill -->
      <button
        class="flex items-center gap-1.5 mr-4 px-2.5 py-1 rounded-full border text-xs font-medium"
        :class="pillClass"
        title="WhatsApp rail status — click to open the rail page"
        @click="$router.push({ name: 'rail' })"
      >
        <span class="w-2 h-2 rounded-full" :class="dotClass" />
        {{ railLabel }}
      </button>
      <div
        class="group flex items-center mr-3 cursor-pointer"
        @click="openWallet()"
      >
        <span class="text-sm text-gray-600 group-hover:text-gray-800">Wallet</span>
        <tw-icon name="heroicons-outline:external-link" class="ml-1 w-4 h-4 text-gray-600 group-hover:text-gray-800" />
      </div>
      <tw-dropdown class="ml-3" origin="right" body-class="top-8">
        <div class="w-7 h-7 rounded-full bg-purple-100 text-purple-600 text-xs font-bold flex items-center justify-center">
          OW
        </div>
        <template #body>
          <ul>
            <li class="px-4 py-2 cursor-pointer hover:bg-purple-50 hover:text-purple-500" @click="signOut">
              Sign out
            </li>
          </ul>
        </template>
      </tw-dropdown>
    </div>
  </div>
</template>

<script>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import TwDropdown from '../TwDropdown.vue'
import TwIcon from '../TwIcon.vue'
import { store, railStateLabel } from '../../lib/store.js'
import { panelLogout } from '../../lib/auth.js'
import { EXPLORER_WALLET, WALLET } from '../../lib/usdt.js'

export default {
  name: 'TheNavbar',
  components: { TwDropdown, TwIcon },
  setup() {
    const router = useRouter()

    const railLabel = computed(() => railStateLabel())
    const dotClass = computed(() => {
      if (store.rail.connected === true) return 'bg-green-400'
      if (store.rail.connected === false) return 'bg-red-400'
      return 'bg-gray-300'
    })
    const pillClass = computed(() => {
      if (store.rail.connected === true) return 'bg-green-50 border-green-200 text-green-700'
      if (store.rail.connected === false) return 'bg-red-50 border-red-200 text-red-600'
      return 'bg-gray-50 border-gray-200 text-gray-500'
    })

    const openWallet = () => window.open(EXPLORER_WALLET + WALLET, '_blank')
    const signOut = () => {
      panelLogout()
      router.push({ name: 'login' })
    }

    return { railLabel, dotClass, pillClass, openWallet, signOut }
  },
}
</script>
