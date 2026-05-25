<script setup lang="ts">
withDefaults(
  defineProps<{
    name: string
    size?: number
    filled?: boolean
  }>(),
  {
    size: 24,
    filled: false,
  },
)
</script>

<template>
  <span
    aria-hidden="true"
    class="material-symbols-outlined app-icon"
    :style="{
      fontSize: `${size}px`,
      fontVariationSettings: `'FILL' ${filled ? 1 : 0}, 'wght' 400, 'GRAD' 0, 'opsz' ${size}`,
    }"
  >
    {{ name }}
  </span>
</template>

<style scoped>
.app-icon {
  align-items: center;
  justify-content: center;
}
</style>

