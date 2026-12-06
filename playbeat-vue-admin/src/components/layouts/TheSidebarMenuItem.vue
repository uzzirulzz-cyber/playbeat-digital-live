<template>
  <div
    class="px-5 flex items-center py-3 cursor-default"
    :class="{ 'bg-purple-50': activeMenu, 'group hover:bg-gray-50': !activeMenu }"
    @click="onClick"
  >
    <tw-icon
      :name="icon"
      class="w-5 h-5 text-gray-400 group-hover:text-gray-500"
      :class="[iconClass, { 'text-purple-500': activeMenu }]"
    />
    <div class="pl-4 flex-grow flex items-center justify-between">
      <div
        class="text-sm text-gray-400 font-medium group-hover:text-gray-500"
        :class="{ 'text-purple-500': activeMenu }"
      >
        {{ text }}
      </div>
      <tw-icon
        v-if="subMenuExists"
        name="heroicons-solid:chevron-down"
        class="w-5 h-5 text-gray-400 transform transition duration-100"
        :class="{ 'rotate-180': showSubMenu }"
      />
      <span
        v-if="pill"
        class="ml-2 inline-flex items-center px-1.5 py-0.5 rounded-full text-[10px] font-semibold"
        :class="pillClass"
      >
        {{ pill }}
      </span>
    </div>
  </div>
  <div v-if="subMenuExists" class="pl-9 h-0 overflow-hidden" :class="{ 'h-auto': showSubMenu }">
    <slot name="sub-menu" />
  </div>
</template>

<script>
import { ref, computed, watch, useSlots } from 'vue'
import { useRoute, useRouter } from 'vue-router'

export default {
  name: 'TheSidebarMenuItem',
  props: {
    text: { type: String, required: true },
    icon: { type: String, required: true },
    iconClass: { type: [String, Array, Object], default: '' },
    route: { type: Object, default: () => ({}) },
    pill: { type: String, default: '' },
    pillClass: { type: String, default: 'bg-gray-100 text-gray-500' },
  },
  setup(props) {
    const slots = useSlots()
    const subMenuExists = computed(() => !!slots['sub-menu'])
    const showSubMenu = ref(false)
    const activeMenu = ref(false)

    const route = useRoute()
    watch(
      route,
      (val) => {
        activeMenu.value = !!(val.name && val.name === props.route?.name)
        if (subMenuExists.value && activeMenu.value) showSubMenu.value = true
      },
      { immediate: true }
    )

    const router = useRouter()
    const onClick = () => {
      if (subMenuExists.value) showSubMenu.value = !showSubMenu.value
      else if (props.route && props.route.name) router.push(props.route)
    }

    return { subMenuExists, showSubMenu, activeMenu, onClick }
  },
}
</script>
