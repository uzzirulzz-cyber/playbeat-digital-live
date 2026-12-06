<template>
  <!-- Toggle sidebar button (mobile) -->
  <button
    class="fixed z-50 bottom-4 right-4 w-16 h-16 rounded-full bg-gray-900 lg:hidden shadow-lg"
    aria-label="Toggle sidebar"
    @click="toggleSidebar"
  >
    <tw-icon
      name="heroicons-solid:menu-alt-4"
      class="btn-toggle w-6 h-6 text-white"
      :class="{ 'opacity-0': showSidebar }"
    />
    <tw-icon
      name="heroicons-solid:x"
      class="btn-toggle w-6 h-6 text-white"
      :class="{ 'opacity-0': !showSidebar }"
    />
  </button>

  <!-- Sidebar overlay -->
  <div
    class="fixed inset-0 bg-black bg-opacity-25 z-30 lg:hidden"
    :class="{ hidden: !showSidebar }"
    @click="showSidebar = false"
  />
  <div
    class="fixed z-40 left-0 top-0 right-24 lg:right-auto lg:w-64 h-screen border-r border-gray-200 overflow-y-auto bg-white"
    :class="{ hidden: allowSidebarHide && !showSidebar }"
  >
    <!-- Header -->
    <header class="flex items-center pt-10 px-5">
      <div class="w-10 h-10 rounded-lg bg-purple-400 flex items-center justify-center shrink-0">
        <span class="text-white font-bold text-lg leading-none">PB</span>
      </div>
      <div class="ml-2 flex flex-col">
        <h1 class="text-sm text-gray-700 font-medium">PlayBeat Digital</h1>
        <p class="text-gray-400 text-xs">Sales Operations Panel</p>
      </div>
    </header>
    <!-- Menu -->
    <div class="mt-14">
      <menu-header text="Command" />
      <menu-item
        icon="heroicons-outline:chart-pie"
        text="Sales Overview"
        :route="{ name: 'overview' }"
      />
      <menu-item
        icon="heroicons-outline:credit-card"
        text="Payments · USDT Verify"
        :route="{ name: 'payments' }"
      />
      <menu-item
        icon="heroicons-outline:chat-alt-2"
        text="WhatsApp Rail"
        :route="{ name: 'rail' }"
        :pill="railPill"
        :pill-class="railPillClass"
      />

      <menu-header class="mt-10" text="PlayBeat Sales" />
      <menu-item
        icon="heroicons-outline:users"
        text="CRM Leads"
        :route="{ name: 'crm' }"
        :pill="String(stats.leadCount)"
        pill-class="bg-purple-100 text-purple-600"
      />
      <menu-item
        icon="heroicons-outline:document-text"
        text="Invoices"
        :route="{ name: 'invoices' }"
        :pill="String(stats.offeredCount)"
        pill-class="bg-blue-100 text-blue-600"
      />
      <menu-item
        icon="heroicons-outline:mail"
        text="Outreach Log"
        :route="{ name: 'outreach' }"
        :pill="`${stats.sent}/${stats.bounced}`"
        pill-class="bg-gray-100 text-gray-500"
      />

      <menu-header class="mt-10" text="Data" />
      <div class="px-5 py-1.5 text-xs text-gray-400 leading-5">
        <p>Snapshot: {{ snapshotDate }}</p>
        <p>Live: TRON chain scan (TronGrid → Tronscan)</p>
        <p class="mt-1 flex items-center gap-1">
          <tw-icon name="heroicons-solid:lock-closed" class="w-3.5 h-3.5" />
          verified sale = worker verify gate
        </p>
      </div>
    </div>

    <p class="px-5 mt-8 mb-8 text-[10px] text-gray-300 leading-4">
      Panel gate is client-side only — real secrets live on the worker. UI shell based on
      ngekoding/admin-panel.
    </p>
  </div>
</template>

<script>
import { ref, computed, watch } from 'vue'
import { useWindowSize } from '@vueuse/core'
import { useRoute } from 'vue-router'

import MenuHeader from './TheSidebarMenuHeader.vue'
import MenuItem from './TheSidebarMenuItem.vue'
import TwIcon from '../TwIcon.vue'
import { SNAPSHOT_STATS, snapshotDate } from '../../lib/snapshot.js'
import { store, railStateLabel } from '../../lib/store.js'

export default {
  name: 'TheSidebar',
  components: {
    MenuHeader,
    MenuItem,
    TwIcon,
  },
  emits: ['visibility-change'],
  setup(_, { emit }) {
    const showSidebar = ref(false)
    const toggleSidebar = () => (showSidebar.value = !showSidebar.value)
    watch(showSidebar, (val) => emit('visibility-change', val))

    const route = useRoute()
    watch(route, () => (showSidebar.value = false))

    const widthBreakpoint = 1024 // Tailwind `lg` breakpoint
    const { width: windowWidth } = useWindowSize()
    watch(windowWidth, (newWidth) => {
      if (newWidth < widthBreakpoint) showSidebar.value = false
    })

    const allowSidebarHide = computed(() => windowWidth.value < widthBreakpoint)

    const stats = SNAPSHOT_STATS
    const railPill = computed(() => (store.rail.checkedAt || store.rail.checking ? railStateLabel() : '—'))
    const railPillClass = computed(() => {
      if (store.rail.connected === true) return 'bg-green-100 text-green-700'
      if (store.rail.connected === false) return 'bg-red-100 text-red-600'
      return 'bg-gray-100 text-gray-500'
    })

    return { showSidebar, toggleSidebar, allowSidebarHide, stats, snapshotDate, railPill, railPillClass }
  },
}
</script>

<style scoped>
.btn-toggle {
  @apply absolute left-1/2 top-1/2 transition duration-300 transform -translate-x-1/2 -translate-y-1/2;
}
</style>
