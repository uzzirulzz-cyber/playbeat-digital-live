<template>
  <div>
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1 class="my-1 text-gray-800 font-bold text-xl">Outreach Log</h1>
        <p class="text-gray-400 text-sm">
          {{ stats.outreachTotal }} entries · {{ stats.sent }} SENT · {{ stats.bounced }} BOUNCED · daily cap {{ OUTREACH_CAP }} emails
        </p>
      </div>
    </div>

    <div class="mt-4">
      <tw-alert type="info">
        <span class="font-medium">No auto-send.</span>
        Drafts are staged and reviewed; nothing leaves without an owner-approved send slot through
        the verified channel. The dispatch-1 bounce history (7 BOUNCED) is kept in the log
        honestly — it is part of the record, not hidden.
      </tw-alert>
    </div>

    <!-- Toolbar -->
    <div class="mt-4 pb-card p-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
      <input v-model="q" type="text" class="pb-input" placeholder="Search recipient, lead, message id…" />
      <select v-model="result" class="pb-input">
        <option value="">All results</option>
        <option value="SENT">SENT ({{ stats.sent }})</option>
        <option value="BOUNCED">BOUNCED ({{ stats.bounced }})</option>
      </select>
      <button class="text-purple-500 hover:underline text-sm font-medium text-left" @click="clearFilters">
        Clear filters
      </button>
    </div>

    <!-- Table -->
    <div class="mt-4 pb-card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="pb-table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Lead</th>
              <th>Recipient</th>
              <th>Log</th>
              <th>Result</th>
              <th>Message ID</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr v-if="!filtered.length">
              <td colspan="6" class="text-center text-gray-400 py-8">No log entries match the current filters.</td>
            </tr>
            <tr v-for="(o, i) in filtered" :key="i">
              <td>{{ o.sent_at }}</td>
              <td class="font-mono text-xs text-gray-500">{{ o.lead_id }}</td>
              <td>{{ o.recipient }}</td>
              <td class="whitespace-normal text-gray-500">{{ o.kind }}</td>
              <td><tw-badge :color="o.result === 'SENT' ? 'green' : 'red'">{{ o.result }}</tw-badge></td>
              <td class="font-mono text-xs text-gray-400">{{ o.message_id || '—' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="px-5 py-3 border-t border-gray-200 text-xs text-gray-400">
        Full summaries live in download/outreach-drafts/ and the sent logs; this ledger mirrors the
        MoonShine Outreach resource.
      </div>
    </div>
  </div>
</template>

<script>
import { computed, ref, watch } from 'vue'
import TwAlert from '../components/TwAlert.vue'
import TwBadge from '../components/TwBadge.vue'
import { SNAPSHOT_STATS as stats, OUTREACH_CAP, snapshotOutreach } from '../lib/snapshot.js'

export default {
  name: 'OutreachLogsPage',
  components: { TwAlert, TwBadge },
  setup() {
    const q = ref('')
    const result = ref('')

    const filtered = computed(() =>
      snapshotOutreach.filter((o) => {
        if (result.value && o.result !== result.value) return false
        if (q.value) {
          const needle = q.value.toLowerCase()
          const hay = [o.recipient, o.lead_id, o.kind, o.summary, o.message_id]
            .join(' ')
            .toLowerCase()
          if (!hay.includes(needle)) return false
        }
        return true
      })
    )

    watch([q, result], () => {})

    const clearFilters = () => {
      q.value = ''
      result.value = ''
    }

    return { q, result, filtered, clearFilters, stats, OUTREACH_CAP }
  },
}
</script>
