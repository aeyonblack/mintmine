<script setup lang="ts">
/**
 * CanvasTabs
 *
 * Reusable tab component for canvas panels.
 * Ensures consistent tab styling across canvas and thread views.
 * Uses mono font for canvas distinction.
 */
const props = withDefaults(
  defineProps<{
    tabs: Array<{ id: string; label: string }>
    modelValue: string
    size?: 'default' | 'compact'
  }>(),
  {
    size: 'default',
  },
)

const emit = defineEmits<{
  (e: 'update:modelValue', value: string): void
}>()
</script>

<template>
  <div class="flex items-center justify-center gap-1 overflow-x-auto scrollbar-hide canvas-font">
    <button
      v-for="tab in props.tabs"
      :key="tab.id"
      @click="emit('update:modelValue', tab.id)"
      class="relative font-semibold uppercase tracking-wider transition-all whitespace-nowrap rounded-lg"
      :class="[
        props.size === 'compact' ? 'px-3 py-2 text-[13px]' : 'px-3 py-2 text-[13px]',
        props.modelValue === tab.id
          ? 'bg-surface-hover text-primary'
          : 'text-tertiary hover:bg-surface-inset hover:text-primary',
      ]"
    >
      {{ tab.label }}
      <span
        v-if="props.modelValue === tab.id"
        class="absolute bottom-0 left-1/2 h-0.5 w-4 -translate-x-1/2 rounded-full bg-mint"
      />
    </button>
  </div>
</template>

<style scoped>
.canvas-font {
  font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, monospace;
  letter-spacing: 0.05em;
}
</style>
