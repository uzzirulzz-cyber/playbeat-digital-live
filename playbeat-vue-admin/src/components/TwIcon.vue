<template>
  <svg
    xmlns="http://www.w3.org/2000/svg"
    viewBox="0 0 24 24"
    aria-hidden="true"
    :fill="solid ? 'currentColor' : 'none'"
    :stroke="solid ? 'none' : 'currentColor'"
    stroke-width="2"
    v-html="body"
  />
</template>

<script>
import { computed } from 'vue'
import { iconSets } from '../lib/icons.js'

export default {
  name: 'TwIcon',
  props: {
    name: { type: String, required: true },
  },
  setup(props) {
    const set = props.name.includes(':') ? props.name.split(':')[0] : 'heroicons-outline'
    const icon = props.name.includes(':') ? props.name.split(':')[1] : props.name
    const body = computed(() => iconSets[set]?.[icon] || null)
    const solid = computed(() => set === 'heroicons-solid')
    return { body, solid }
  },
}
</script>
