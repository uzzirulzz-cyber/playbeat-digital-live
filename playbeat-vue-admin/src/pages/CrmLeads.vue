<template>
  <div>
    <div class="flex flex-wrap items-center justify-between gap-3">
      <div>
        <h1 class="my-1 text-gray-800 font-bold text-xl">CRM Leads</h1>
        <p class="text-gray-400 text-sm">
          Snapshot {{ snapshotDate }} · {{ stats.leadCount }} leads · pipeline EV {{ money0(stats.pipelineEv) }}
        </p>
      </div>
    </div>

    <!-- Toolbar -->
    <div class="mt-4 pb-card p-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
      <input v-model="q" type="text" class="pb-input" placeholder="Search business, ID, website, industry…" />
      <select v-model="stage" class="pb-input">
        <option value="">All stages</option>
        <option v-for="s in stages" :key="s" :value="s">{{ s }} ({{ stats.stages[s] || 0 }})</option>
      </select>
      <select v-model="country" class="pb-input">
        <option value="">All countries</option>
        <option v-for="c in countries" :key="c" :value="c">{{ c }}</option>
      </select>
      <div class="flex gap-3">
        <select v-model="minScore" class="pb-input">
          <option :value="0">Any score</option>
          <option :value="50">Score ≥ 50</option>
          <option :value="60">Score ≥ 60</option>
          <option :value="70">Score ≥ 70</option>
        </select>
        <tw-button type="default" size="sm" icon="heroicons-outline:filter" @click="clearFilters">Clear</tw-button>
      </div>
    </div>

    <p class="mt-3 text-xs text-gray-400">Showing {{ pageRows.length }} of {{ filtered.length }} (score-sorted desc, page {{ page }}/{{ pageCount }})</p>

    <!-- Table -->
    <div class="mt-2 pb-card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="pb-table">
          <thead>
            <tr>
              <th>Lead</th>
              <th>Business</th>
              <th>Country</th>
              <th>Industry</th>
              <th class="text-center">Score</th>
              <th>Stage</th>
              <th class="text-right">EV</th>
              <th>Follow-up</th>
              <th />
            </tr>
          </thead>
          <tbody class="divide-y divide-gray-100">
            <tr v-if="!pageRows.length">
              <td colspan="9" class="text-center text-gray-400 py-8">No leads match the current filters.</td>
            </tr>
            <tr v-for="l in pageRows" :key="l.lead_id">
              <td class="font-mono text-xs text-gray-500">{{ l.lead_id }}</td>
              <td>
                <p class="font-medium text-gray-700">{{ l.business_name }}</p>
                <p class="text-xs text-gray-400">{{ l.website || '—' }}</p>
              </td>
              <td>{{ l.country }}</td>
              <td>{{ l.industry }}</td>
              <td class="text-center"><tw-badge :color="scoreColor(l.score)">{{ l.score }}</tw-badge></td>
              <td><tw-badge :color="stageColor(l.status)">{{ l.status }}</tw-badge></td>
              <td class="text-right font-medium text-gray-700">{{ money0(l.expected_value_usd) }}</td>
              <td>
                <span :class="{ 'text-red-500': overdue(l.next_follow_up) }">
                  {{ l.next_follow_up || '—' }}
                </span>
              </td>
              <td>
                <button class="text-purple-500 hover:underline text-xs font-medium" @click="selected = l">
                  details
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div class="px-5 py-3 border-t border-gray-200 flex items-center justify-between text-sm">
        <tw-button type="default" size="sm" icon="heroicons-outline:chevron-left" :disabled="page <= 1" @click="page--">
          Prev
        </tw-button>
        <span class="text-xs text-gray-400">{{ page }} / {{ pageCount }}</span>
        <tw-button type="default" size="sm" :disabled="page >= pageCount" @click="page++">
          Next <tw-icon name="heroicons-outline:chevron-right" class="w-3.5 h-3.5" />
        </tw-button>
      </div>
    </div>

    <!-- Detail modal -->
    <tw-modal v-if="selected" :title="`${selected.lead_id} — ${selected.business_name}`" max-width="44rem" @close="selected = null">
      <div class="grid grid-cols-2 gap-3 text-sm">
        <div><p class="text-xs text-gray-400">Industry</p><p class="text-gray-700">{{ selected.industry }}</p></div>
        <div><p class="text-xs text-gray-400">Country</p><p class="text-gray-700">{{ selected.country }}</p></div>
        <div><p class="text-xs text-gray-400">Score</p><tw-badge :color="scoreColor(selected.score)">{{ selected.score }} / 100</tw-badge></div>
        <div><p class="text-xs text-gray-400">Stage</p><tw-badge :color="stageColor(selected.status)">{{ selected.status }}</tw-badge></div>
        <div><p class="text-xs text-gray-400">Expected value (catalog list)</p><p class="text-gray-700">{{ money(selected.expected_value_usd) }}</p></div>
        <div><p class="text-xs text-gray-400">Next follow-up</p><p class="text-gray-700">{{ selected.next_follow_up || '—' }}</p></div>
        <div class="col-span-2"><p class="text-xs text-gray-400">Website</p><p class="text-gray-700 break-all">{{ selected.website || '—' }}</p></div>
        <div class="col-span-2"><p class="text-xs text-gray-400">Contact channel</p><p class="text-gray-700">{{ selected.contact_channel || '—' }}</p></div>
        <div class="col-span-2"><p class="text-xs text-gray-400">Decision maker</p><p class="text-gray-700">{{ selected.decision_maker || '—' }}</p></div>
        <div class="col-span-2"><p class="text-xs text-gray-400">Product of interest</p><p class="font-mono text-xs text-gray-700">{{ selected.product_of_interest || '—' }}</p></div>
        <div class="col-span-2">
          <p class="text-xs text-gray-400 mb-1">Notes (with sources & research date)</p>
          <p class="text-xs text-gray-600 whitespace-pre-line bg-gray-50 border border-gray-200 rounded-md p-3 max-h-56 overflow-y-auto">
            {{ selected.notes || '—' }}
          </p>
        </div>
      </div>
    </tw-modal>
  </div>
</template>

<script>
import { computed, ref, watch } from 'vue'
import TwBadge from '../components/TwBadge.vue'
import TwButton from '../components/TwButton.vue'
import TwIcon from '../components/TwIcon.vue'
import TwModal from '../components/TwModal.vue'
import { money, money0, daysFromToday } from '../lib/format.js'
import { SNAPSHOT_STATS as stats, snapshotDate, snapshotLeads } from '../lib/snapshot.js'

const PAGE_SIZE = 20

export default {
  name: 'CrmLeadsPage',
  components: { TwBadge, TwButton, TwIcon, TwModal },
  setup() {
    const q = ref('')
    const stage = ref('')
    const country = ref('')
    const minScore = ref(0)
    const page = ref(1)
    const selected = ref(null)

    const stages = Object.keys(stats.stages).sort()
    const countries = [...new Set(snapshotLeads.map((l) => l.country))].sort()

    const filtered = computed(() =>
      snapshotLeads
        .filter((l) => {
          if (stage.value && l.status !== stage.value) return false
          if (country.value && l.country !== country.value) return false
          if ((l.score || 0) < minScore.value) return false
          if (q.value) {
            const needle = q.value.toLowerCase()
            const hay = [l.business_name, l.lead_id, l.website, l.industry, l.country]
              .join(' ')
              .toLowerCase()
            if (!hay.includes(needle)) return false
          }
          return true
        })
        .sort((a, b) => (b.score || 0) - (a.score || 0))
    )

    const pageCount = computed(() => Math.max(1, Math.ceil(filtered.value.length / PAGE_SIZE)))
    const pageRows = computed(() => filtered.value.slice((page.value - 1) * PAGE_SIZE, page.value * PAGE_SIZE))

    watch([q, stage, country, minScore], () => (page.value = 1))

    const clearFilters = () => {
      q.value = ''
      stage.value = ''
      country.value = ''
      minScore.value = 0
    }

    const scoreColor = (s) => (s >= 70 ? 'green' : s >= 60 ? 'yellow' : 'gray')
    const stageColor = (s) => ({ Researched: 'gray', Contacted: 'blue', Qualified: 'green' }[s] || 'gray')
    const overdue = (iso) => {
      const d = daysFromToday(iso)
      return d !== null && d < 0
    }

    return {
      q,
      stage,
      country,
      minScore,
      page,
      selected,
      stages,
      countries,
      filtered,
      pageRows,
      pageCount,
      clearFilters,
      scoreColor,
      stageColor,
      overdue,
      stats,
      snapshotDate,
      money,
      money0,
    }
  },
}
</script>
