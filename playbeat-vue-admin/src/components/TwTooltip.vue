<template>
  <span ref="anchorRef" class="relative inline-block group" tabindex="0">
    <slot name="default" />
    <transition
      enter-from-class="opacity-0"
      enter-active-class="transition duration-100 ease-out-quad"
      enter-to-class="opacity-100"
    >
      <span
        v-if="visible"
        class="absolute z-20 px-2 py-1 rounded-md bg-gray-900 text-white text-xs whitespace-nowrap shadow-md pointer-events-none"
        :class="posClass"
      >
        {{ text }}
      </span>
    </transition>
  </span>
</template>

<script>
import { ref } from 'vue'
import { useElementHover } from '@vueuse/core'

export default {
  name: 'TwTooltip',
  props: {
    text: { type: String, required: true },
    position: {
      type: String,
      default: 'top',
      validator(value) {
        return ['top', 'bottom'].includes(value)
      },
    },
  },
  setup(props) {
    const anchorRef = ref(null)
    const visible = useElementHover(anchorRef)
    return {
      anchorRef,
      visible,
      posClass: props.position === 'top' ? 'bottom-full mb-1.5 left-1/2 -translate-x-1/2' : 'top-full mt-1.5 left-1/2 -translate-x-1/2',
    }
  },
}
</script>
