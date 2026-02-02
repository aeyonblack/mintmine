<script setup lang="ts">
/**
 * CreateAlertButton - Button to trigger alert creation modal
 *
 * Premium design with sky blue accent
 */
import { Bell } from 'lucide-vue-next'

defineEmits<{
  (e: 'click'): void
}>()
</script>

<template>
  <button
    @click="$emit('click')"
    class="inline-flex items-center gap-2 px-4 py-2 bg-sky-500/10 hover:bg-sky-500/20 border border-sky-500/30 hover:border-sky-500/50 text-sky-400 hover:text-sky-300 rounded-lg transition-all duration-200 shadow-lg shadow-sky-500/10 hover:shadow-sky-500/20 mono-font font-medium text-sm"
  >
    <Bell :size="16" />
    <span>Track Topic</span>
  </button>
</template>

<style scoped>
.mono-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  letter-spacing: -0.01em;
}
</style>
