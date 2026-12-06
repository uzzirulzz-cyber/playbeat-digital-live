<template>
  <div>
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1 class="my-1 text-gray-800 font-bold text-xl">Invoices</h1>
        <p class="text-gray-400 text-sm">Issued quotations ledger (snapshot {{ snapshotDate }})</p>
      </div>
    </div>

    <div class="mt-4">
      <tw-alert type="warn">
        <span class="font-medium">USDT payment policy.</span>
        An invoice is paid ONLY when a USDT TRC-20 transfer to the official wallet passes the
        six-rule on-chain verification (exact amount ±$0.005, ≥15 solidified confirmations,
        explorer hash). Marking paid-verified happens through the worker verify flow — this panel
        never flips status on promises, emails or screenshots.
      </tw-alert>
    </div>

    <!-- Totals -->
    <div class="mt-5 grid gap-5 sm:grid-cols-3">
      <div class="bg-blue-50 rounded-xl p-5">
        <p class="text-2xl font-bold text-blue-600">{{ money(offeredTotal) }}</p>
        <p class="mt-1 text-sm text-blue-600">Offered / accepted ({{ offeredCount }} invoices)</p>
      </div>
      <div class="bg-green-50 rounded-xl p-5">
        <p class="text-2xl font-bold text-green-600">$0.00</p>
        <p class="mt-1 text-sm text-green-600">Paid-verified (0 invoices)</p>
        <p class="mt-2 text-xs text-green-500">Nothing has passed the on-chain gate yet — honest $0.</p>
      </div>
      <div class="bg-gray-50 rounded-xl p-5">
        <p class="text-2xl font-bold text-gray-600">{{ money0(stats.pipelineEv) }}</p>
        <p class="mt-1 text-sm text-gray-500">Pipeline EV across {{ stats.leadCount }} leads</p>
      </div>
    </div>

    <!-- Table -->
    <div class="mt-5 pb-card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="pb-table">
          <thead>
            <tr>
              <th>Reference</th>
              <th>Company</th>
              <th>SKU</th>
              <th>Tier</th>
              <th class="text-right">Amount</th>
              <th>Issued</th>
              <th>Status</th>
              <th>Sent to</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr v-for="inv in snapshotInvoices" :key="inv.reference">
              <td class="font-medium text-gray-700">{{ inv.reference }}</td>
              <td>
                <p>{{ inv.company }}</p>
                <p class="text-xs text-gray-400">{{ inv.lead_id }}</p>
              </td>
              <td class="font-mono text-xs">{{ inv.sku }}</td>
              <td>{{ inv.tier }}</td>
              <td class="text-right font-medium">{{ money(inv.amount_usd) }}</td>
              <td>{{ inv.issued_at }}</td>
              <td><tw-badge :color="statusColor(inv.status)">{{ inv.status }}</tw-badge></td>
              <td class="text-xs text-gray-500">{{ inv.sent_to }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="px-5 py-3 border-t border-gray-200 text-xs text-gray-400">
        Quotation message IDs are preserved in the snapshot for exact-to-the-cent traceability.
      </div>
    </div>
  </div>
</template>

<script>
import TwAlert from '../components/TwAlert.vue'
import TwBadge from '../components/TwBadge.vue'
import { money, money0 } from '../lib/format.js'
import { SNAPSHOT_STATS as stats, snapshotDate, snapshotInvoices } from '../lib/snapshot.js'

export default {
  name: 'InvoicesPage',
  components: { TwAlert, TwBadge },
  setup() {
    const statusColor = (s) =>
      ({ offered: 'blue', accepted: 'purple', 'paid-verified': 'green', void: 'gray' }[s] || 'gray')
    const offeredTotal = snapshotInvoices
      .filter((i) => ['offered', 'accepted'].includes(i.status))
      .reduce((s, i) => s + parseFloat(i.amount_usd), 0)
    const offeredCount = snapshotInvoices.filter((i) => ['offered', 'accepted'].includes(i.status)).length

    return { statusColor, offeredTotal, offeredCount, snapshotInvoices, snapshotDate, stats, money, money0 }
  },
}
</script>
