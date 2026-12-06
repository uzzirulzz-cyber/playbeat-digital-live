<template>
  <span class="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium" :class="cls">
    <slot />
  </span>
</template>

<script>
const COLORS = {
  green: 'bg-green-100 text-green-800',
  red: 'bg-red-100 text-red-700',
  yellow: 'bg-yellow-100 text-yellow-800',
  blue: 'bg-blue-100 text-blue-700',
  purple: 'bg-purple-100 text-purple-700',
  gray: 'bg-gray-100 text-gray-600',
}
export default {
  name: 'TwBadge',
  props: {
    color: { type: String, default: 'gray' },
  },
  computed: {
    cls() {
      return COLORS[this.color] || COLORS.gray
    },
  },
}
</script>
