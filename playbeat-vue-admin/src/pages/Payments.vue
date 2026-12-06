<template>
  <div>
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1 class="my-1 text-gray-800 font-bold text-xl">Payments · USDT Verify</h1>
        <p class="text-gray-400 text-sm">Advisory on-chain console — rule-by-rule, no optimism</p>
      </div>
    </div>

    <!-- Constants -->
    <div class="mt-4 pb-card p-5">
      <h2 class="text-base font-medium text-gray-800 mb-3">Gate constants</h2>
      <div class="grid gap-3 sm:grid-cols-2 text-sm">
        <div class="rounded-lg bg-gray-50 border border-gray-200 px-3 py-2">
          <p class="text-xs text-gray-400">Official wallet (recipient)</p>
          <p class="font-mono text-xs text-gray-700 break-all">{{ WALLET }}</p>
        </div>
        <div class="rounded-lg bg-gray-50 border border-gray-200 px-3 py-2">
          <p class="text-xs text-gray-400">Official USDT TRC-20 contract</p>
          <p class="font-mono text-xs text-gray-700 break-all">{{ CONTRACT }}</p>
        </div>
        <div class="rounded-lg bg-gray-50 border border-gray-200 px-3 py-2">
          <p class="text-xs text-gray-400">Minimum solidified confirmations</p>
          <p class="font-mono text-xs text-gray-700">{{ MIN_CONF }}</p>
        </div>
        <div class="rounded-lg bg-gray-50 border border-gray-200 px-3 py-2">
          <p class="text-xs text-gray-400">Invoice amount tolerance</p>
          <p class="font-mono text-xs text-gray-700">±$0.005 (exact to the cent)</p>
        </div>
      </div>
    </div>

    <!-- Verify form -->
    <div class="mt-5 pb-card p-5">
      <h2 class="text-base font-medium text-gray-800">Verify a transaction hash</h2>
      <div class="mt-3 flex flex-col sm:flex-row gap-3">
        <input
          v-model="txid"
          type="text"
          class="pb-input font-mono text-xs sm:flex-1"
          placeholder="64-hex TRON transaction hash"
          @keydown.enter="run"
        />
        <tw-button type="primary" :loading="busy" icon="heroicons-outline:clipboard-check" @click="run">
          Verify
        </tw-button>
      </div>

      <!-- Verdict -->
      <div v-if="verdict" class="mt-5">
        <div
          class="rounded-lg border p-4 flex flex-wrap items-center justify-between gap-3"
          :class="verdict.ok ? 'bg-green-50 border-green-300' : verdict.verdict === 'INVALID INPUT' ? 'bg-gray-50 border-gray-300' : 'bg-red-50 border-red-300'"
        >
          <div class="flex items-center gap-3">
            <tw-icon
              :name="verdict.ok ? 'heroicons-solid:check-circle' : 'heroicons-solid:x-circle'"
              class="w-8 h-8"
              :class="verdict.ok ? 'text-green-500' : 'text-red-500'"
            />
            <div>
              <p class="text-lg font-bold" :class="verdict.ok ? 'text-green-600' : 'text-red-600'">
                {{ verdict.verdict }}
              </p>
              <p class="text-xs text-gray-400">checked {{ dateTimeFmt(verdict.checkedAt) }}</p>
            </div>
          </div>
          <a
            v-if="verdict.explorerUrl"
            class="text-sm text-purple-500 hover:underline flex items-center gap-1"
            :href="verdict.explorerUrl"
            target="_blank"
            rel="noopener noreferrer"
          >
            Explorer hash <tw-icon name="heroicons-outline:external-link" class="w-4 h-4" />
          </a>
        </div>

        <!-- Rules -->
        <div class="mt-4 overflow-x-auto border border-gray-200 rounded-lg">
          <table class="pb-table">
            <thead>
              <tr><th>Rule</th><th>Status</th><th>Detail</th></tr>
            </thead>
            <tbody class="divide-y divide-gray-100">
              <tr v-for="(r, i) in verdict.rules" :key="i">
                <td class="font-medium text-gray-700">{{ r.rule }}</td>
                <td>
                  <span v-if="r.ok === true" class="inline-flex items-center gap-1 text-green-600 text-xs font-medium">
                    <tw-icon name="heroicons-solid:check-circle" class="w-4 h-4" /> PASS
                  </span>
                  <span v-else-if="r.ok === false" class="inline-flex items-center gap-1 text-red-500 text-xs font-medium">
                    <tw-icon name="heroicons-solid:x-circle" class="w-4 h-4" /> FAIL
                  </span>
                  <span v-else class="inline-flex items-center gap-1 text-gray-400 text-xs font-medium">
                    <tw-icon name="heroicons-solid:minus-circle" class="w-4 h-4" /> N/A
                  </span>
                </td>
                <td class="whitespace-normal text-gray-500">{{ r.detail }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- Advisory -->
    <div class="mt-5">
      <tw-alert type="warn">
        <span class="font-medium">This console is advisory.</span> The official go signal for a
        delivered sale is the worker's own
        <span class="font-mono text-xs">POST /api/payments/usdt/verify</span> — the delivery worker
        never counts a sale from panel UI state. A pass here still must match the worker's verdict.
      </tw-alert>
    </div>

    <!-- Invoice ledger -->
    <div class="mt-5 pb-card overflow-hidden">
      <div class="px-5 py-4 border-b border-gray-200">
        <h2 class="text-base font-medium text-gray-800">Invoice ledger (snapshot)</h2>
        <p class="text-xs text-gray-400">
          Invoices are marked paid-verified ONLY after an on-chain pass — never on promises, emails
          or screenshots. This panel is read-only; marking happens via the worker verify flow.
        </p>
      </div>
      <div class="overflow-x-auto">
        <table class="pb-table">
          <thead>
            <tr>
              <th>Reference</th><th>Company</th><th>SKU</th><th class="text-right">Amount</th><th>Issued</th><th>Status</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr v-for="inv in snapshotInvoices" :key="inv.reference">
              <td class="font-medium text-gray-700">{{ inv.reference }}</td>
              <td>{{ inv.company }} <span class="text-gray-400">({{ inv.lead_id }})</span></td>
              <td class="font-mono text-xs">{{ inv.sku }}</td>
              <td class="text-right font-medium">{{ money(inv.amount_usd) }}</td>
              <td>{{ inv.issued_at }}</td>
              <td><tw-badge :color="statusColor(inv.status)">{{ inv.status }}</tw-badge></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import TwAlert from '../components/TwAlert.vue'
import TwBadge from '../components/TwBadge.vue'
import TwButton from '../components/TwButton.vue'
import TwIcon from '../components/TwIcon.vue'
import { dateTimeFmt, money } from '../lib/format.js'
import { snapshotInvoices } from '../lib/snapshot.js'
import { CONTRACT, MIN_CONF, WALLET, verify } from '../lib/usdt.js'

export default {
  name: 'PaymentsPage',
  components: { TwAlert, TwBadge, TwButton, TwIcon },
  setup() {
    const txid = ref('')
    const busy = ref(false)
    const verdict = ref(null)

    const run = async () => {
      if (busy.value) return
      busy.value = true
      try {
        verdict.value = await verify(txid.value)
      } catch (e) {
        verdict.value = {
          txid: txid.value,
          explorerUrl: '',
          verdict: 'SCAN ERROR',
          ok: false,
          rules: [{ rule: 'On-chain access', ok: false, detail: e?.message || String(e) }],
          checkedAt: new Date().toISOString(),
        }
      } finally {
        busy.value = false
      }
    }

    const statusColor = (s) =>
      ({ offered: 'blue', accepted: 'purple', 'paid-verified': 'green', void: 'gray' }[s] || 'gray')

    return { txid, busy, verdict, run, statusColor, WALLET, CONTRACT, MIN_CONF, snapshotInvoices, dateTimeFmt, money }
  },
}
</script>
