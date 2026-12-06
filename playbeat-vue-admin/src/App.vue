<template>
  <DefaultLayout v-if="!isBare">
    <router-view />
  </DefaultLayout>
  <router-view v-else />
</template>

<script>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import DefaultLayout from './layouts/DefaultLayout.vue'

export default {
  name: 'App',
  components: { DefaultLayout },
  setup() {
    const route = useRoute()
    const isBare = computed(() => !!route.meta.bare)
    return { isBare }
  },
}
</script>
