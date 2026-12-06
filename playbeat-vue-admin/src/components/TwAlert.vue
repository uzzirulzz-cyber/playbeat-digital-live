<template>
  <div class="rounded-lg border p-4 text-sm flex gap-3" :class="cls">
    <tw-icon :name="icon" class="w-5 h-5 mt-0.5 shrink-0" />
    <div class="min-w-0"><slot /></div>
  </div>
</template>

<script>
const TYPES = {
  info: { cls: 'bg-blue-50 border-blue-200 text-blue-800', icon: 'heroicons-solid:information-circle' },
  warn: { cls: 'bg-yellow-50 border-yellow-200 text-yellow-800', icon: 'heroicons-solid:exclamation' },
  danger: { cls: 'bg-red-50 border-red-200 text-red-700', icon: 'heroicons-solid:exclamation-circle' },
  success: { cls: 'bg-green-50 border-green-200 text-green-800', icon: 'heroicons-solid:check-circle' },
  neutral: { cls: 'bg-gray-50 border-gray-200 text-gray-600', icon: 'heroicons-solid:information-circle' },
}
export default {
  name: 'TwAlert',
  props: {
    type: { type: String, default: 'info' },
  },
  computed: {
    cls() {
      return TYPES[this.type]?.cls
    },
    icon() {
      return TYPES[this.type]?.icon
    },
  },
}
</script>
