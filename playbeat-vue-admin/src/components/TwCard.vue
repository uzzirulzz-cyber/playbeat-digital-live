<template>
  <div class="pb-card p-5" :class="$attrs.class">
    <slot />
  </div>
</template>

<script>
export default {
  name: 'TwCard',
  inheritAttrs: false,
}
</script>
