<template>
  <teleport to="body">
    <div class="fixed inset-0 z-40 bg-black/30" @click="$emit('close')" />
    <div class="fixed inset-0 z-50 flex items-start justify-center p-4 sm:p-8 overflow-y-auto">
      <div class="w-full bg-white rounded-xl border border-gray-200 shadow-xl" :style="{ maxWidth }" @click.stop>
        <div class="flex items-center justify-between px-5 py-3.5 border-b border-gray-200">
          <h3 class="text-base font-medium text-gray-800">{{ title }}</h3>
          <button class="text-gray-400 hover:text-gray-600" aria-label="Close" @click="$emit('close')">
            <tw-icon name="heroicons-solid:x" class="w-5 h-5" />
          </button>
        </div>
        <div class="px-5 py-4"><slot /></div>
        <div v-if="$slots.footer" class="px-5 py-3 border-t border-gray-200 flex justify-end gap-2">
          <slot name="footer" />
        </div>
      </div>
    </div>
  </teleport>
</template>

<script>
export default {
  name: 'TwModal',
  props: {
    title: { type: String, default: '' },
    maxWidth: { type: String, default: '40rem' },
  },
  emits: ['close'],
}
</script>
