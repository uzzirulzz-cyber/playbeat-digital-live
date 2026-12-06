<template>
  <div>
    <!-- Header -->
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1 class="my-1 text-gray-800 font-bold text-xl">Sales Overview</h1>
        <p class="text-gray-400 text-sm">
          Snapshot {{ snapshotDate }} · live chain scan · verified sale = worker verify gate
        </p>
      </div>
      <tw-button type="default" :loading="loading" icon="heroicons-outline:refresh" @click="refresh">
        Refresh scan
      </tw-button>
    </div>

    <!-- Truth alert -->
    <div class="mt-4">
      <tw-alert type="info">
        <span class="font-medium">Revenue truth.</span>
        The only revenue that counts is a real client payment in USDT TRC-20 to the official
        wallet, exact-to-the-cent match against an issued invoice (±$0.005), with ≥15 solidified
        confirmations and an explorer hash as proof. Until then verified revenue is
        <span class="font-semibold">{{ money(truth?.verifiedUsd || '0.00') }}</span> — stated honestly, every day.
      </tw-alert>
    </div>

    <!-- Metric tiles -->
    <div class="mt-5 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
      <div class="bg-green-50 rounded-xl p-5">
        <div class="flex items-center justify-between">
          <tw-icon name="heroicons-outline:cash" class="w-8 h-8 text-green-500" />
          <tw-badge color="green">LIVE</tw-badge>
        </div>
        <p class="mt-4 text-2xl font-bold text-green-600">
          {{ loading && !truth ? '…' : money(truth?.verifiedUsd ?? '—') }}
        </p>
        <p class="mt-1 text-sm text-green-600">Verified revenue</p>
        <p class="mt-2 text-xs text-green-500">
          {{ truth ? `${truth.verifiedCount} verified · ${truth.pendingCount} pending · scan ${truth.source}` : (scanError || 'scan unavailable') }}
        </p>
      </div>
      <div class="bg-yellow-50 rounded-xl p-5">
        <tw-icon name="heroicons-outline:document-text" class="w-8 h-8 text-yellow-500" />
        <p class="mt-4 text-2xl font-bold text-yellow-600">{{ money(stats.offeredUsd) }}</p>
        <p class="mt-1 text-sm text-yellow-600">Offered invoices EV</p>
        <p class="mt-2 text-xs text-yellow-500">{{ snapshotInvoices.length }} issued invoices (offered/accepted) — awaiting on-chain verification</p>
      </div>
      <div class="bg-purple-50 rounded-xl p-5">
        <tw-icon name="heroicons-outline:chart-pie" class="w-8 h-8 text-purple-500" />
        <p class="mt-4 text-2xl font-bold text-purple-600">{{ money0(stats.pipelineEv) }}</p>
        <p class="mt-1 text-sm text-purple-600">Pipeline EV (catalog list prices)</p>
        <p class="mt-2 text-xs text-purple-500">{{ stats.leadCount }} leads · score ≥60: {{ stats.scoreGE60 }} · snapshot</p>
      </div>
      <div class="bg-blue-50 rounded-xl p-5">
        <tw-icon name="heroicons-outline:mail" class="w-8 h-8 text-blue-500" />
        <p class="mt-4 text-2xl font-bold text-blue-600">{{ stats.outreachTotal }}</p>
        <p class="mt-1 text-sm text-blue-600">Outreach log entries</p>
        <p class="mt-2 text-xs text-blue-500">{{ stats.sent }} SENT · {{ stats.bounced }} BOUNCED (dispatch-1 history kept honestly)</p>
      </div>
    </div>

    <!-- Targets strip -->
    <div class="mt-5 pb-card p-5">
      <div class="flex flex-wrap items-center gap-x-10 gap-y-2 text-sm">
        <span class="text-gray-500">Month target: <span class="font-medium text-gray-700">{{ MONTHLY_TARGET.sales }} sales / {{ money(MONTHLY_TARGET.revenueUsd) }}</span></span>
        <span class="text-gray-500">Actual: <span class="font-medium text-red-500">0 sales / $0.00 verified</span></span>
        <span class="text-gray-500">Gap: <span class="font-medium text-red-500">full — reported honestly in the daily report</span></span>
        <span class="text-gray-400 text-xs">The 10 historical wallet inflows ({{ money(1920.99) }} total) are the owner's own deposits and are never counted as revenue.</span>
      </div>
    </div>

    <!-- Inflows table -->
    <div class="mt-5 pb-card overflow-hidden">
      <div class="px-5 py-4 border-b border-gray-200 flex items-center justify-between">
        <div>
          <h2 class="text-base font-medium text-gray-800">Recent wallet inflows</h2>
          <p class="text-xs text-gray-400">
            Last 50 confirmed USDT TRC-20 transfers to the official wallet · solidified height
            {{ truth ? truth.solidifiedHeight ?? 'unavailable' : '—' }} ({{ truth?.solidifiedSource || '—' }})
          </p>
        </div>
        <tw-badge :color="truth ? 'green' : 'gray'">{{ truth ? 'source: ' + truth.source : 'no scan' }}</tw-badge>
      </div>
      <div class="overflow-x-auto">
        <table class="pb-table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Tx</th>
              <th>From</th>
              <th class="text-right">Amount</th>
              <th>Match</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr v-if="!truth && !scanError">
              <td colspan="5" class="text-center text-gray-400 py-8">Loading scan…</td>
            </tr>
            <tr v-else-if="scanError">
              <td colspan="5" class="text-center text-red-500 py-8">
                Scan failed: {{ scanError }} — the panel stays at $0.00 rather than guessing.
              </td>
            </tr>
            <tr v-else-if="!inflows.length">
              <td colspan="5" class="text-center text-gray-400 py-8">No confirmed USDT TRC-20 inflows in the scan window.</td>
            </tr>
            <tr v-for="row in inflows" :key="row.txid">
              <td>{{ dateFmt(row.blockTimestamp ? new Date(row.blockTimestamp).toISOString() : null) }}</td>
              <td>
                <a class="text-purple-500 hover:underline" :href="EXPLORER_TX + row.txid" target="_blank" rel="noopener noreferrer">
                  {{ txidShort(row.txid) }}
                </a>
              </td>
              <td class="text-gray-400">{{ addrShort(row.from) }}</td>
              <td class="text-right font-medium text-gray-700">{{ money(row.amountUsd) }}</td>
              <td>
                <tw-badge v-if="row.invoice" color="green">{{ row.invoice.reference }}</tw-badge>
                <tw-badge v-else color="gray">unmatched (owner deposit)</tw-badge>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Deal watch -->
    <div class="mt-5 grid gap-5 lg:grid-cols-2">
      <div class="pb-card p-5">
        <div class="flex items-center justify-between">
          <h2 class="text-base font-medium text-gray-800">Deal watch — MFD Solution Services</h2>
          <tw-badge color="yellow">WATCH</tw-badge>
        </div>
        <div class="mt-3 grid grid-cols-2 gap-3 text-sm">
          <div><p class="text-xs text-gray-400">Offered</p><p class="font-medium text-gray-700">{{ money(MFD.amountUsd) }} (2 invoices)</p></div>
          <div><p class="text-xs text-gray-400">Next follow-up</p><p class="font-medium text-gray-700">{{ MFD.nextFollowUp }} <span class="text-gray-400">({{ relDue(MFD.nextFollowUp) }})</span></p></div>
          <div><p class="text-xs text-gray-400">Contact</p><p class="font-medium text-gray-700 break-all">{{ MFD.contact }}</p></div>
          <div><p class="text-xs text-gray-400">State</p><p class="font-medium text-gray-700">No reply, no payment yet</p></div>
        </div>
        <p class="mt-3 text-xs text-gray-400">
          Any follow-up send requires an owner-approved slot — drafts are staged in
          download/outreach-drafts, never auto-sent.
        </p>
      </div>
      <div class="pb-card p-5">
        <h2 class="text-base font-medium text-gray-800">Stage distribution (snapshot)</h2>
        <div class="mt-3 space-y-2">
          <div v-for="(count, stage) in stats.stages" :key="stage" class="flex items-center gap-3 text-sm">
            <span class="w-24 text-gray-400">{{ stage }}</span>
            <div class="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
              <div class="h-full bg-purple-400 rounded-full" :style="{ width: (count / stats.leadCount * 100) + '%' }" />
            </div>
            <span class="w-8 text-right text-gray-600">{{ count }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { computed, onMounted, ref } from 'vue'
import TwAlert from '../components/TwAlert.vue'
import TwBadge from '../components/TwBadge.vue'
import TwButton from '../components/TwButton.vue'
import TwIcon from '../components/TwIcon.vue'
import { dateFmt, money, money0, relDue, txidShort, addrShort } from '../lib/format.js'
import {
  SNAPSHOT_STATS as stats,
  MFD,
  MONTHLY_TARGET,
  snapshotDate,
  snapshotInvoices,
} from '../lib/snapshot.js'
import { EXPLORER_TX, revenueTruth, clearScanCache } from '../lib/usdt.js'

export default {
  name: 'SalesOverviewPage',
  components: { TwAlert, TwBadge, TwButton, TwIcon },
  setup() {
    const loading = ref(false)
    const truth = ref(null)
    const scanError = ref(null)

    const load = async () => {
      loading.value = true
      scanError.value = null
      try {
        truth.value = await revenueTruth()
      } catch (e) {
        truth.value = null
        scanError.value = e?.message || String(e)
      } finally {
        loading.value = false
      }
    }

    const refresh = async () => {
      clearScanCache()
      await load()
    }

    onMounted(load)

    const inflows = computed(() => (truth.value?.inflows || []).slice(0, 10))

    return {
      loading,
      truth,
      scanError,
      inflows,
      refresh,
      stats,
      MFD,
      MONTHLY_TARGET,
      snapshotDate,
      snapshotInvoices,
      EXPLORER_TX,
      money,
      money0,
      dateFmt,
      relDue,
      txidShort,
      addrShort,
    }
  },
}
</script>
